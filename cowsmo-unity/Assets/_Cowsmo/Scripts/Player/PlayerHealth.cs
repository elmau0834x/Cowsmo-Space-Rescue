using System.Collections;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.SceneManagement;

public class PlayerHealth : MonoBehaviour
{
    [Header("Salud del Jugador")]
    public int maxHealth = 100;
    [SerializeField] private int currentHealth;

    [Header("Invulnerabilidad tras Daño")]
    public float invulnerabilityDuration = 0.8f;
    public bool blinkOnDamage = true;
    public float blinkInterval = 0.1f;

    [Header("Muerte y Respawn / Reinicio")]
    public bool respawnAtStartPosition = true;
    public Transform respawnPoint;                 // Opcional: si lo dejas vacío, usa la posición inicial
    public float deathDelay = 0.6f;
    public bool reloadSceneIfNoRespawn = false;

    [Header("Eventos (Opcional)")]
    public UnityEvent<int, int> onHealthChanged;  // (vidaActual, vidaMaxima)
    public UnityEvent onPlayerDamaged;
    public UnityEvent onPlayerDied;

    private bool isInvulnerable = false;
    private bool isDead = false;
    private Vector3 initialPosition;
    private Renderer[] renderers;

    public int CurrentHealth => currentHealth;
    public bool IsDead => isDead;

    void Awake()
    {
        currentHealth = maxHealth;
        initialPosition = transform.position;
        renderers = GetComponentsInChildren<Renderer>(true);
    }

    void Start()
    {
        onHealthChanged?.Invoke(currentHealth, maxHealth);
    }

    public void TakeDamage(int amount)
    {
        if (isDead || isInvulnerable || amount <= 0) return;

        currentHealth = Mathf.Max(0, currentHealth - amount);
        onHealthChanged?.Invoke(currentHealth, maxHealth);
        onPlayerDamaged?.Invoke();

        if (currentHealth <= 0)
        {
            StartCoroutine(HandleDeathRoutine());
            return;
        }

        if (invulnerabilityDuration > 0f)
        {
            StartCoroutine(InvulnerabilityRoutine());
        }
    }

    public void Heal(int amount)
    {
        if (isDead || amount <= 0) return;

        currentHealth = Mathf.Min(maxHealth, currentHealth + amount);
        onHealthChanged?.Invoke(currentHealth, maxHealth);
    }

    IEnumerator InvulnerabilityRoutine()
    {
        isInvulnerable = true;
        float elapsed = 0f;

        while (elapsed < invulnerabilityDuration)
        {
            if (blinkOnDamage)
            {
                SetRenderersVisible(false);
                yield return new WaitForSeconds(blinkInterval);
                SetRenderersVisible(true);
                yield return new WaitForSeconds(Mathf.Max(0.01f, blinkInterval));
                elapsed += blinkInterval * 2f;
            }
            else
            {
                elapsed += Time.deltaTime;
                yield return null;
            }
        }

        SetRenderersVisible(true);
        isInvulnerable = false;
    }

    IEnumerator HandleDeathRoutine()
    {
        isDead = true;
        onPlayerDied?.Invoke();

        yield return new WaitForSeconds(deathDelay);

        if (respawnAtStartPosition)
        {
            Vector3 targetPos = respawnPoint != null ? respawnPoint.position : initialPosition;

            Rigidbody2D rb2d = GetComponent<Rigidbody2D>();
            if (rb2d != null)
            {
                rb2d.linearVelocity = Vector2.zero;
                rb2d.position = new Vector2(targetPos.x, targetPos.y);
            }

            Rigidbody rb3d = GetComponent<Rigidbody>();
            if (rb3d != null && !rb3d.isKinematic)
            {
                rb3d.linearVelocity = Vector3.zero;
            }

            transform.position = targetPos;
            currentHealth = maxHealth;
            isDead = false;
            isInvulnerable = false;
            SetRenderersVisible(true);
            onHealthChanged?.Invoke(currentHealth, maxHealth);
        }
        else if (reloadSceneIfNoRespawn)
        {
            Scene currentScene = SceneManager.GetActiveScene();
            SceneManager.LoadScene(currentScene.buildIndex);
        }
        else
        {
            gameObject.SetActive(false);
        }
    }

    void SetRenderersVisible(bool visible)
    {
        if (renderers == null) return;
        foreach (Renderer r in renderers)
        {
            if (r != null) r.enabled = visible;
        }
    }
}