using UnityEngine;
using UnityEngine.UI;

public class HealthBarUI : MonoBehaviour
{
    [Header("Referencias")]
    public PlayerHealth playerHealth;
    public Image fillImage;

    [Header("Suavizado")]
    public bool smoothFill = true;
    public float smoothSpeed = 10f;

    private float targetFill = 1f;

    void Awake()
    {
        if (playerHealth == null)
        {
            playerHealth = FindAnyObjectByType<PlayerHealth>();
        }
    }

    void OnEnable()
    {
        if (playerHealth != null)
        {
            playerHealth.onHealthChanged.AddListener(UpdateHealthBar);
            UpdateHealthBar(playerHealth.CurrentHealth, playerHealth.maxHealth);
            if (fillImage != null)
            {
                fillImage.fillAmount = targetFill;
            }
        }
    }

    void OnDisable()
    {
        if (playerHealth != null)
        {
            playerHealth.onHealthChanged.RemoveListener(UpdateHealthBar);
        }
    }

    void Update()
    {
        if (fillImage == null) return;

        if (smoothFill)
        {
            fillImage.fillAmount = Mathf.Lerp(fillImage.fillAmount, targetFill, Time.deltaTime * smoothSpeed);
        }
        else
        {
            fillImage.fillAmount = targetFill;
        }
    }

    public void UpdateHealthBar(int currentHealth, int maxHealth)
    {
        if (maxHealth <= 0)
        {
            targetFill = 0f;
            return;
        }

        targetFill = Mathf.Clamp01((float)currentHealth / maxHealth);
    }
}