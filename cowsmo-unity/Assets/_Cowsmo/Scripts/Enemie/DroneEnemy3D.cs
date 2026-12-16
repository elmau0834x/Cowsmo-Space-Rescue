using UnityEngine;

[RequireComponent(typeof(Rigidbody2D), typeof(BoxCollider2D))]
public class DroneEnemy2D : MonoBehaviour, IThrowableEnemy
{
    [Header("Patrullaje en Eje X")]
    public float patrolSpeed = 2.5f;
    public float patrolDistance = 4f;         // Distancia hacia cada lado desde el punto inicial
    public float hoverAmplitude = 0.2f;       // Flotación vertical suave (0 para desactivar)
    public float hoverFrequency = 2f;
    public bool startMovingRight = true;

    [Header("Giro Visual del Bot")]
    public Transform visualModel;             // Opcional: hijo 3D/sprite del bot (si está vacío, busca el primer hijo)
    public bool invertFacing = false;         // Márcalo si el bot quedó mirando al lado contrario

    [Header("Detección de Muro y Enemigos al Lanzar (2D)")]
    public LayerMask wallLayers;              // Capas 2D que cuentan como muro/escenario
    public string wallTag = "Wall";           // Tag opcional para tu bloque muro (ej. "Wall" o "Muro")
    public float minImpactSpeed = 3.5f;       // Velocidad relativa mínima al chocar para detonar
    public int explosionDamage = 30;
    public GameObject explosionPrefab;

    [Header("Audio de Explosión (SFX)")]
    public AudioClip explosionClip;           // Arrastra aquí tu clip de explosión (ej. Expl...)
    [Range(0f, 1f)] public float explosionVolume = 1f;

    [Header("Daño al Jugador (Patrullando)")]
    public int contactDamageToPlayer = 10;

    private Rigidbody2D rb2d;
    private BoxCollider2D boxCol2D;
    private Vector3 startPosition;
    private Vector3 baseRootScale;
    private Vector3 baseVisualEuler;
    private int initialDirection = 1;
    private int moveDirection = 1;
    private bool hasChildVisual = false;
    private bool isHeld = false;
    private bool isLaunched = false;
    private bool hasExploded = false;

    void Awake()
    {
        rb2d = GetComponent<Rigidbody2D>();
        boxCol2D = GetComponent<BoxCollider2D>();

        // Evita que la física 2D gire o trabe el cuerpo del bot
        rb2d.constraints = RigidbodyConstraints2D.FreezeRotation;

        baseRootScale = transform.localScale;
        startPosition = transform.position;

        initialDirection = startMovingRight ? 1 : -1;
        moveDirection = initialDirection;

        // Si no asignaste visualModel y hay un hijo visual, lo toma automáticamente
        if (visualModel == null && transform.childCount > 0)
        {
            visualModel = transform.GetChild(0);
        }

        if (visualModel != null && visualModel != transform)
        {
            hasChildVisual = true;
            baseVisualEuler = visualModel.localEulerAngles;
        }

        UpdateFacing();
    }

    void FixedUpdate()
    {
        if (isHeld || isLaunched || hasExploded) return;

        // Patrullaje de ida y vuelta en X
        float offsetX = transform.position.x - startPosition.x;
        if (offsetX >= patrolDistance && moveDirection > 0)
        {
            moveDirection = -1;
            UpdateFacing();
        }
        else if (offsetX <= -patrolDistance && moveDirection < 0)
        {
            moveDirection = 1;
            UpdateFacing();
        }

        float nextX = rb2d.position.x + moveDirection * patrolSpeed * Time.fixedDeltaTime;
        float nextY = startPosition.y + Mathf.Sin(Time.time * hoverFrequency) * hoverAmplitude;

        rb2d.MovePosition(new Vector2(nextX, nextY));
    }

    void UpdateFacing()
    {
        int effectiveDir = invertFacing ? -moveDirection : moveDirection;

        if (hasChildVisual && visualModel != null)
        {
            // Gira 180° solo el modelo visual hijo respecto a su rotación inicial
            bool turnedAround = effectiveDir != initialDirection;
            float targetY = turnedAround ? baseVisualEuler.y + 180f : baseVisualEuler.y;
            visualModel.localRotation = Quaternion.Euler(baseVisualEuler.x, targetY, baseVisualEuler.z);
        }
        else
        {
            // Si no hay hijo visual, voltea escala en X sin tocar la rotación del Rigidbody2D
            Vector3 scale = baseRootScale;
            scale.x = Mathf.Abs(baseRootScale.x) * (effectiveDir >= 0 ? 1f : -1f);
            transform.localScale = scale;
        }
    }

    // Llamado por MagnetGun al atrapar al enemigo
    public void OnGrabbedByMagnet()
    {
        isHeld = true;
        isLaunched = false;
    }

    // Llamado por MagnetGun al soltar/lanzar al enemigo
    public void OnLaunched(Vector3 launchImpulse)
    {
        isHeld = false;
        isLaunched = true;

        if (Mathf.Abs(launchImpulse.x) > 0.01f)
        {
            moveDirection = launchImpulse.x >= 0f ? 1 : -1;
            UpdateFacing();
        }
    }

    void OnCollisionEnter2D(Collision2D collision)
    {
        if (hasExploded || isHeld) return;

        GameObject other = collision.gameObject;

        // 1. Patrullando normal y toca al jugador
        if (!isLaunched)
        {
            if (other.CompareTag("Player"))
            {
                other.SendMessage("TakeDamage", contactDamageToPlayer, SendMessageOptions.DontRequireReceiver);
            }
            return;
        }

        // 2. Lanzado por MagnetGun: ignorar al jugador aunque el collider esté en un hijo
        if (other.CompareTag("Player") || other.GetComponentInParent<PlayerHealth>() != null)
        {
            if (collision.collider != null && boxCol2D != null)
            {
                Physics2D.IgnoreCollision(boxCol2D, collision.collider, true);
            }
            return;
        }

        // Choque contra otro enemigo 2D
        DroneEnemy2D otherDrone = other.GetComponentInParent<DroneEnemy2D>();
        if (otherDrone != null && otherDrone != this)
        {
            otherDrone.TakeDamage(explosionDamage);
            Explode();
            return;
        }

        // Choque contra la máquina de Bio-Bloom
        BioBloomMachine machine = other.GetComponentInParent<BioBloomMachine>();
        if (machine != null)
        {
            machine.TakeDamage(explosionDamage);
            Explode();
            return;
        }

        // Choque contra muro por Layer 2D o por Tag
        bool hitWallLayer = ((1 << other.layer) & wallLayers) != 0;
        bool hitWallTag = !string.IsNullOrEmpty(wallTag) && other.CompareTag(wallTag);

        if ((hitWallLayer || hitWallTag) && collision.relativeVelocity.magnitude >= minImpactSpeed)
        {
            Explode();
        }
    }

    public void TakeDamage(int amount)
    {
        if (hasExploded) return;
        Explode();
    }

    public void Explode()
    {
        if (hasExploded) return;
        hasExploded = true;
        isLaunched = false;

        if (explosionClip != null)
        {
            if (GameSceneManager.Instance != null && GameSceneManager.Instance.sfxSource != null)
            {
                GameSceneManager.Instance.PlaySFX(explosionClip, explosionVolume);
            }
            else
            {
                AudioSource.PlayClipAtPoint(explosionClip, transform.position, explosionVolume);
            }
        }

        if (explosionPrefab != null)
        {
            Instantiate(explosionPrefab, transform.position, Quaternion.identity);
        }

        Destroy(gameObject);
    }
}