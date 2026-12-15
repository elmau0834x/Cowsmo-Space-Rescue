using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;

public class MagnetGun : MonoBehaviour
{
    public enum HeldObjectType
    {
        None,
        Puzzle3D,
        Enemy3D,
        Enemy2D
    }

    private class SuckingCollectible
    {
        public Collectible collectible;
        public Rigidbody rb3D;
        public Rigidbody2D rb2D;
    }

    [Header("Animación de Aspirado")]
    public Animator playerAnimator;
    public string vacuumBoolParameter = "IsAspirando";
    public float emptySuctionAnimDuration = 0.35f; // Pulso corto si presionas E sin atrapar nada (0 para desactivar)
    private int vacuumHash;
    private float emptySuctionTimer = 0f;
    private bool lastVacuumAnimState = false;

    [Header("Efectos de Sonido (SFX)")]
    public AudioClip suctionClip;                  // Sonido al activar el imán (presionar E)
    public AudioClip catchClip;                    // Sonido opcional al atrapar enemigo/bloque
    public AudioClip throwClip;                    // Sonido al lanzar enemigo o soltar bloque
    public AudioClip collectClip;                  // Sonido opcional al absorber moneda/energía
    [Range(0f, 1f)] public float sfxVolume = 1f;
    public AudioSource fallbackAudioSource;        // Opcional: respaldo si no hay GameSceneManager

    [Header("Interfaz (HUD)")]
    public HUDController hud;

    [Header("Prefabs de Collectibles")]
    public GameObject coinPrefab; // Arrastra aquí el prefab de tu moneda
    public string coinItemID = "coin";
    public int coinValue = 1;

    [Header("Detección y Succión Gradual")]
    public float suctionRange = 6f;
    public LayerMask interactableLayer;        // Capa para objetos/enemigos 3D
    public LayerMask interactableLayer2D;      // Capa para enemigos/objetos 2D (si aplica)
    public Transform holdPoint;
    public bool autoOffsetByObjectWidth = true;  // Evita que objetos largos atraviesen a Moo-ry
    public float holdSurfacePadding = 0.05f;     // Margen extra entre el borde del objeto y holdPoint
    public float suctionSpeed = 14f;             // Velocidad a la que viaja el objeto al ser aspirado
    public float collectArrivalDistance = 0.6f;  // Distancia para considerar absorbido el Collectible
    public float holdSnapDistance = 0.08f;       // Distancia para fijarlo exacto en holdPoint

    [Header("Impulso al Soltar (Puzzle 3D)")]
    public float throwHorizontalForce = 2.5f;
    public float throwUpwardForce = 0.2f;
    public float collisionGraceTime = 0.18f;

    [Header("Impulso al Lanzar (Enemigos 2D y 3D)")]
    public float enemyThrowHorizontalForce = 12f; // Buen tramo horizontal para lanzar enemigos
    public float enemyThrowUpwardForce = 1.5f;

    private readonly List<SuckingCollectible> activeSuctions = new List<SuckingCollectible>();
    private readonly HashSet<EntityId> incomingIds = new HashSet<EntityId>();

    private bool isHoldingObject = false;
    private bool isPullingToHoldPoint = false;
    private HeldObjectType heldType = HeldObjectType.None;
    private float heldHalfWidth = 0f;

    // Referencias 3D
    private Rigidbody heldObjectRb3D;
    private Collider heldObjectCollider3D;
    private Collider playerCollider3D;
    private Collider2D heldPlatformCollider2D;

    // Referencias 2D
    private Rigidbody2D heldObjectRb2D;
    private Collider2D heldObjectCollider2D;
    private Collider2D playerCollider2D;

    private IThrowableEnemy heldEnemy;

    private float originalDrag3D;
    private bool originalUseGravity3D;

    private float originalLinearDamping2D;
    private float originalGravityScale2D;

    void Awake()
    {
        playerCollider3D = GetComponent<Collider>();
        if (playerCollider3D == null) playerCollider3D = GetComponentInParent<Collider>();
        if (playerCollider3D == null) playerCollider3D = GetComponentInChildren<Collider>();

        playerCollider2D = GetComponent<Collider2D>();
        if (playerCollider2D == null) playerCollider2D = GetComponentInParent<Collider2D>();
        if (playerCollider2D == null) playerCollider2D = GetComponentInChildren<Collider2D>();

        vacuumHash = Animator.StringToHash(vacuumBoolParameter);

        if (playerAnimator == null) playerAnimator = GetComponent<Animator>();
        if (playerAnimator == null) playerAnimator = GetComponentInChildren<Animator>();
        if (playerAnimator == null) playerAnimator = GetComponentInParent<Animator>();

        if (fallbackAudioSource == null) fallbackAudioSource = GetComponent<AudioSource>();
    }

    void Start()
    {
        if (hud == null)
        {
            hud = FindAnyObjectByType<HUDController>();
        }

        SetVacuumAnimation(false);
    }

    void Update()
    {
        if (emptySuctionTimer > 0f)
        {
            emptySuctionTimer -= Time.deltaTime;
        }

        if (isHoldingObject)
        {
            bool missing3D = (heldType == HeldObjectType.Puzzle3D || heldType == HeldObjectType.Enemy3D)
                             && (heldObjectRb3D == null || !heldObjectRb3D.gameObject.activeInHierarchy);
            bool missing2D = heldType == HeldObjectType.Enemy2D
                             && (heldObjectRb2D == null || !heldObjectRb2D.gameObject.activeInHierarchy);

            if (missing3D || missing2D)
            {
                ClearHeldState();
            }
        }

        if (Keyboard.current != null && Keyboard.current.eKey.wasPressedThisFrame)
        {
            if (isHoldingObject)
            {
                ReleaseObject();
            }
            else
            {
                PlayMagnetSFX(suctionClip);

                bool caughtSomething = TryInteract();
                if (!caughtSomething && emptySuctionAnimDuration > 0f)
                {
                    emptySuctionTimer = emptySuctionAnimDuration;
                }
            }
        }

        UpdateVacuumAnimationState();
    }

    void UpdateVacuumAnimationState()
    {
        bool shouldAnimate = isHoldingObject || activeSuctions.Count > 0 || emptySuctionTimer > 0f;
        if (shouldAnimate != lastVacuumAnimState)
        {
            lastVacuumAnimState = shouldAnimate;
            SetVacuumAnimation(shouldAnimate);
        }
    }

    bool TryInteract()
    {
        // 1. Buscar en física 3D
        Collider[] hits3D = Physics.OverlapSphere(transform.position, suctionRange, interactableLayer);
        Collider closest3D = null;
        float minDist3D = Mathf.Infinity;

        foreach (Collider hit in hits3D)
        {
            if (hit == null || hit.gameObject == gameObject) continue;
            if (incomingIds.Contains(hit.gameObject.GetEntityId())) continue;

            float dist = Vector3.Distance(transform.position, hit.transform.position);
            if (dist < minDist3D)
            {
                minDist3D = dist;
                closest3D = hit;
            }
        }

        // 2. Buscar en física 2D (por ejemplo enemigos con BoxCollider2D + Rigidbody2D)
        LayerMask mask2D = interactableLayer2D.value != 0 ? interactableLayer2D : interactableLayer;
        Collider2D[] hits2D = Physics2D.OverlapCircleAll(transform.position, suctionRange, mask2D);
        Collider2D closest2D = null;
        float minDist2D = Mathf.Infinity;

        foreach (Collider2D hit in hits2D)
        {
            if (hit == null || hit.gameObject == gameObject) continue;
            if (incomingIds.Contains(hit.gameObject.GetEntityId())) continue;

            float dist = Vector2.Distance(transform.position, hit.transform.position);
            if (dist < minDist2D)
            {
                minDist2D = dist;
                closest2D = hit;
            }
        }

        // Elegir el objetivo más cercano entre 3D y 2D
        if (closest2D != null && (closest3D == null || minDist2D <= minDist3D))
        {
            Collectible collectible2D = closest2D.GetComponentInParent<Collectible>();
            if (collectible2D != null)
            {
                StartPullingCollectible(collectible2D, closest2D.gameObject);
                return true;
            }

            IThrowableEnemy enemy2D = closest2D.GetComponentInParent<IThrowableEnemy>();
            Rigidbody2D rb2D = closest2D.GetComponentInParent<Rigidbody2D>();
            if (rb2D == null) rb2D = closest2D.GetComponent<Rigidbody2D>();

            if (enemy2D != null && rb2D != null && rb2D.bodyType != RigidbodyType2D.Kinematic)
            {
                StartHoldingEnemy2D(rb2D, closest2D, enemy2D);
                return true;
            }
        }

        if (closest3D == null) return false;

        // Collectible 3D (monedas, chatarra, energía)
        Collectible collectible3D = closest3D.GetComponentInParent<Collectible>();
        if (collectible3D != null)
        {
            StartPullingCollectible(collectible3D, closest3D.gameObject);
            return true;
        }

        // Enemigo 3D
        IThrowableEnemy enemy3D = closest3D.GetComponentInParent<IThrowableEnemy>();
        Rigidbody rb3D = closest3D.GetComponentInParent<Rigidbody>();
        if (rb3D == null) rb3D = closest3D.GetComponent<Rigidbody>();

        if (enemy3D != null && rb3D != null && !rb3D.isKinematic)
        {
            StartHoldingObject3D(rb3D, closest3D, HeldObjectType.Enemy3D, enemy3D);
            return true;
        }

        // Puzzle 3D
        if (rb3D != null && !rb3D.isKinematic)
        {
            StartHoldingObject3D(rb3D, closest3D, HeldObjectType.Puzzle3D, null);
            return true;
        }

        return false;
    }

    void StartPullingCollectible(Collectible collectible, GameObject hitObject)
    {
        incomingIds.Add(collectible.gameObject.GetEntityId());
        if (hitObject != null)
        {
            incomingIds.Add(hitObject.GetEntityId());
        }

        Rigidbody rb3D = collectible.GetComponent<Rigidbody>();
        if (rb3D != null)
        {
            rb3D.useGravity = false;
            rb3D.isKinematic = true;
        }

        Rigidbody2D rb2D = collectible.GetComponent<Rigidbody2D>();
        if (rb2D != null)
        {
            rb2D.gravityScale = 0f;
            rb2D.bodyType = RigidbodyType2D.Kinematic;
        }

        Collider col3D = hitObject != null ? hitObject.GetComponent<Collider>() : null;
        if (playerCollider3D != null && col3D != null)
        {
            Physics.IgnoreCollision(playerCollider3D, col3D, true);
        }

        Collider2D col2D = hitObject != null ? hitObject.GetComponent<Collider2D>() : null;
        if (playerCollider2D != null && col2D != null)
        {
            Physics2D.IgnoreCollision(playerCollider2D, col2D, true);
        }

        activeSuctions.Add(new SuckingCollectible
        {
            collectible = collectible,
            rb3D = rb3D,
            rb2D = rb2D
        });

        UpdateVacuumAnimationState();
    }

    void StartHoldingObject3D(Rigidbody rb, Collider col, HeldObjectType type, IThrowableEnemy enemy)
    {
        heldObjectRb3D = rb;
        heldObjectCollider3D = col;
        heldType = type;
        heldEnemy = enemy;

        // Calcula la mitad del ancho del objeto para sostenerlo desde su borde y no desde su centro
        heldHalfWidth = (autoOffsetByObjectWidth && col != null) ? col.bounds.extents.x : 0f;

        isHoldingObject = true;
        isPullingToHoldPoint = true;
        emptySuctionTimer = 0f;

        incomingIds.Add(rb.gameObject.GetEntityId());

        originalDrag3D = heldObjectRb3D.linearDamping;
        originalUseGravity3D = heldObjectRb3D.useGravity;

        heldObjectRb3D.linearVelocity = Vector3.zero;
        heldObjectRb3D.angularVelocity = Vector3.zero;
        heldObjectRb3D.isKinematic = true;
        heldObjectRb3D.useGravity = false;

        heldPlatformCollider2D = heldObjectRb3D.GetComponentInChildren<Collider2D>();
        if (heldPlatformCollider2D != null)
        {
            heldPlatformCollider2D.enabled = false;
        }

        if (playerCollider3D != null && heldObjectCollider3D != null)
        {
            Physics.IgnoreCollision(playerCollider3D, heldObjectCollider3D, true);
        }

        PlayMagnetSFX(catchClip);
        heldEnemy?.OnGrabbedByMagnet();
        UpdateVacuumAnimationState();
    }

    void StartHoldingEnemy2D(Rigidbody2D rb2D, Collider2D col2D, IThrowableEnemy enemy)
    {
        heldObjectRb2D = rb2D;
        heldObjectCollider2D = col2D;
        heldType = HeldObjectType.Enemy2D;
        heldEnemy = enemy;

        // Calcula la mitad del ancho del enemigo 2D
        heldHalfWidth = (autoOffsetByObjectWidth && col2D != null) ? col2D.bounds.extents.x : 0f;

        isHoldingObject = true;
        isPullingToHoldPoint = true;
        emptySuctionTimer = 0f;

        incomingIds.Add(rb2D.gameObject.GetEntityId());

        originalLinearDamping2D = heldObjectRb2D.linearDamping;
        originalGravityScale2D = heldObjectRb2D.gravityScale;

        heldObjectRb2D.linearVelocity = Vector2.zero;
        heldObjectRb2D.angularVelocity = 0f;
        heldObjectRb2D.bodyType = RigidbodyType2D.Kinematic;
        heldObjectRb2D.gravityScale = 0f;

        if (playerCollider2D != null && heldObjectCollider2D != null)
        {
            Physics2D.IgnoreCollision(playerCollider2D, heldObjectCollider2D, true);
        }

        PlayMagnetSFX(catchClip);
        heldEnemy?.OnGrabbedByMagnet();
        UpdateVacuumAnimationState();
    }

    void ReleaseObject()
    {
        float facingDirection = GetFacingDirection();

        if (heldType == HeldObjectType.Enemy2D && heldObjectRb2D != null)
        {
            incomingIds.Remove(heldObjectRb2D.gameObject.GetEntityId());

            heldObjectRb2D.bodyType = RigidbodyType2D.Dynamic;
            heldObjectRb2D.gravityScale = originalGravityScale2D;
            heldObjectRb2D.linearDamping = originalLinearDamping2D;
            heldObjectRb2D.linearVelocity = Vector2.zero;
            heldObjectRb2D.angularVelocity = 0f;

            Vector2 ejectForce2D = new Vector2(
                facingDirection * enemyThrowHorizontalForce,
                enemyThrowUpwardForce
            );
            heldObjectRb2D.AddForce(ejectForce2D, ForceMode2D.Impulse);

            PlayMagnetSFX(throwClip);
            heldEnemy?.OnLaunched(new Vector3(ejectForce2D.x, ejectForce2D.y, 0f));

            if (playerCollider2D != null && heldObjectCollider2D != null)
            {
                StartCoroutine(ReenableCollision2DAfterDelay(playerCollider2D, heldObjectCollider2D, collisionGraceTime));
            }
        }
        else if (heldObjectRb3D != null)
        {
            incomingIds.Remove(heldObjectRb3D.gameObject.GetEntityId());

            heldObjectRb3D.isKinematic = false;
            heldObjectRb3D.useGravity = originalUseGravity3D;
            heldObjectRb3D.linearDamping = originalDrag3D;
            heldObjectRb3D.linearVelocity = Vector3.zero;
            heldObjectRb3D.angularVelocity = Vector3.zero;

            if (heldPlatformCollider2D != null)
            {
                heldPlatformCollider2D.enabled = true;
            }

            Collider releasedCollider = heldObjectCollider3D;
            bool isEnemy = heldType == HeldObjectType.Enemy3D;
            float hForce = isEnemy ? enemyThrowHorizontalForce : throwHorizontalForce;
            float vForce = isEnemy ? enemyThrowUpwardForce : throwUpwardForce;

            Vector3 ejectForce3D = new Vector3(
                facingDirection * hForce,
                vForce,
                0f
            );
            heldObjectRb3D.AddForce(ejectForce3D, ForceMode.Impulse);

            PlayMagnetSFX(throwClip);

            if (isEnemy && heldEnemy != null)
            {
                heldEnemy.OnLaunched(ejectForce3D);
            }

            if (playerCollider3D != null && releasedCollider != null)
            {
                StartCoroutine(ReenableCollision3DAfterDelay(playerCollider3D, releasedCollider, collisionGraceTime));
            }
        }

        ClearHeldState();
    }

    Vector3 GetAdjustedHoldPosition()
    {
        if (holdPoint == null) return transform.position;

        float totalOffset = autoOffsetByObjectWidth ? (heldHalfWidth + holdSurfacePadding) : 0f;
        float facingDir = GetFacingDirection();

        return holdPoint.position + new Vector3(facingDir * totalOffset, 0f, 0f);
    }

    void FixedUpdate()
    {
        Vector3 baseTargetPoint = holdPoint != null ? holdPoint.position : transform.position;

        // 1. Mover gradualmente los Collectibles hasta absorberlos
        for (int i = activeSuctions.Count - 1; i >= 0; i--)
        {
            SuckingCollectible entry = activeSuctions[i];
            if (entry.collectible == null || entry.collectible.gameObject == null)
            {
                activeSuctions.RemoveAt(i);
                continue;
            }

            Transform itemTransform = entry.collectible.transform;
            Vector3 nextPos = Vector3.MoveTowards(
                itemTransform.position,
                baseTargetPoint,
                suctionSpeed * Time.fixedDeltaTime
            );

            if (entry.rb3D != null)
            {
                entry.rb3D.MovePosition(nextPos);
            }
            else if (entry.rb2D != null)
            {
                entry.rb2D.MovePosition(new Vector2(nextPos.x, nextPos.y));
            }
            else
            {
                itemTransform.position = nextPos;
            }

            if (Vector3.Distance(nextPos, baseTargetPoint) <= collectArrivalDistance)
            {
                ConsumeCollectible(entry);
                activeSuctions.RemoveAt(i);
            }
        }

        // 2. Mover gradualmente el objeto o enemigo atrapado hacia el punto ajustado por su ancho
        if (!isHoldingObject || holdPoint == null) return;

        Vector3 adjustedTarget = GetAdjustedHoldPosition();

        if (heldType == HeldObjectType.Enemy2D && heldObjectRb2D != null)
        {
            Vector2 target2D = new Vector2(adjustedTarget.x, adjustedTarget.y);
            if (isPullingToHoldPoint)
            {
                Vector2 next2D = Vector2.MoveTowards(
                    heldObjectRb2D.position,
                    target2D,
                    suctionSpeed * Time.fixedDeltaTime
                );
                heldObjectRb2D.MovePosition(next2D);

                if (Vector2.Distance(next2D, target2D) <= holdSnapDistance)
                {
                    isPullingToHoldPoint = false;
                }
            }
            else
            {
                heldObjectRb2D.MovePosition(target2D);
            }
        }
        else if (heldObjectRb3D != null)
        {
            if (isPullingToHoldPoint)
            {
                Vector3 next3D = Vector3.MoveTowards(
                    heldObjectRb3D.position,
                    adjustedTarget,
                    suctionSpeed * Time.fixedDeltaTime
                );
                heldObjectRb3D.MovePosition(next3D);

                if (Vector3.Distance(next3D, adjustedTarget) <= holdSnapDistance)
                {
                    isPullingToHoldPoint = false;
                }
            }
            else
            {
                heldObjectRb3D.MovePosition(adjustedTarget);
                heldObjectRb3D.MoveRotation(holdPoint.rotation);
            }
        }
    }

    void ConsumeCollectible(SuckingCollectible entry)
    {
        Collectible item = entry.collectible;
        if (item == null) return;

        incomingIds.Remove(item.gameObject.GetEntityId());

        bool isCoinByPrefab = coinPrefab != null && item.gameObject.name.StartsWith(coinPrefab.name);
        string resolvedId = isCoinByPrefab ? coinItemID : item.itemID;
        int resolvedQuantity = isCoinByPrefab && item.quantity <= 0 ? coinValue : item.quantity;

        PlayerInventory inventory = GetComponent<PlayerInventory>();
        if (inventory != null)
        {
            inventory.AddCollectible(resolvedId, resolvedQuantity);
        }

        if (hud != null && resolvedId == hud.energyItemID)
        {
            hud.AddEnergy(resolvedQuantity);
        }

        PlayMagnetSFX(collectClip);
        Destroy(item.gameObject);
    }

    float GetFacingDirection()
    {
        // 1. Usa la posición de holdPoint respecto a Moo-ry (ya cambia de lado al girar)
        if (holdPoint != null)
        {
            float offsetFromPlayer = holdPoint.position.x - transform.position.x;
            if (Mathf.Abs(offsetFromPlayer) > 0.05f)
            {
                return offsetFromPlayer < 0f ? -1f : 1f;
            }
        }

        // 2. Respaldo si gira rotando 180° en Y
        float yAngle = Mathf.DeltaAngle(0f, transform.eulerAngles.y);
        if (Mathf.Abs(yAngle) > 90f)
        {
            return -1f;
        }

        // 3. Respaldo si voltea un SpriteRenderer hijo con flipX
        SpriteRenderer sr = GetComponentInChildren<SpriteRenderer>();
        if (sr != null)
        {
            return sr.flipX ? -1f : 1f;
        }

        // 4. Respaldo por escala en X
        return transform.localScale.x >= 0f ? 1f : -1f;
    }

    IEnumerator ReenableCollision3DAfterDelay(Collider playerCol, Collider itemCol, float delay)
    {
        yield return new WaitForSeconds(delay);
        if (playerCol != null && itemCol != null)
        {
            Physics.IgnoreCollision(playerCol, itemCol, false);
        }
    }

    IEnumerator ReenableCollision2DAfterDelay(Collider2D playerCol, Collider2D itemCol, float delay)
    {
        yield return new WaitForSeconds(delay);
        if (playerCol != null && itemCol != null)
        {
            Physics2D.IgnoreCollision(playerCol, itemCol, false);
        }
    }

    void ClearHeldState()
    {
        if (heldObjectRb3D != null)
        {
            incomingIds.Remove(heldObjectRb3D.gameObject.GetEntityId());
        }
        if (heldObjectRb2D != null)
        {
            incomingIds.Remove(heldObjectRb2D.gameObject.GetEntityId());
        }

        heldObjectRb3D = null;
        heldObjectCollider3D = null;
        heldPlatformCollider2D = null;
        heldObjectRb2D = null;
        heldObjectCollider2D = null;
        heldEnemy = null;
        heldType = HeldObjectType.None;
        heldHalfWidth = 0f;
        isHoldingObject = false;
        isPullingToHoldPoint = false;

        UpdateVacuumAnimationState();
    }

    void OnDrawGizmosSelected()
    {
        Gizmos.color = Color.cyan;
        Gizmos.DrawWireSphere(transform.position, suctionRange);
    }

    void SetVacuumAnimation(bool isVacuuming)
    {
        if (playerAnimator != null)
        {
            playerAnimator.SetBool(vacuumHash, isVacuuming);
        }
    }

    void PlayMagnetSFX(AudioClip clip)
    {
        if (clip == null) return;

        if (GameSceneManager.Instance != null && GameSceneManager.Instance.sfxSource != null)
        {
            GameSceneManager.Instance.PlaySFX(clip, sfxVolume);
        }
        else if (fallbackAudioSource != null)
        {
            fallbackAudioSource.PlayOneShot(clip, sfxVolume);
        }
    }
}

public interface IThrowableEnemy
{
    void OnGrabbedByMagnet();
    void OnLaunched(Vector3 launchVelocityOrImpulse);
}