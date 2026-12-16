using UnityEngine;

public class WaterRespawn2D : MonoBehaviour
{
    [Header("Configuración de Agua y Respawn")]
    public LayerMask waterLayer;          // Selecciona el layer "agua" (si lo dejas en Nothing, lo busca por nombre)
    public Transform customSpawnPoint;    // Opcional: déjalo vacío para usar el punto exacto donde inicia el jugador
    public int damageOnWater = 0;         // Opcional: 0 solo regresa al inicio; > 0 también resta vida en PlayerHealth

    private Vector3 startPosition;
    private Rigidbody2D rb2d;
    private PlayerHealth playerHealth;

    void Awake()
    {
        startPosition = transform.position;
        rb2d = GetComponent<Rigidbody2D>();
        playerHealth = GetComponent<PlayerHealth>();

        // Si no se eligió en el Inspector, busca automáticamente el layer "agua"
        if (waterLayer.value == 0)
        {
            int layerIndex = LayerMask.NameToLayer("agua");
            if (layerIndex == -1) layerIndex = LayerMask.NameToLayer("Agua");

            if (layerIndex != -1)
            {
                waterLayer = 1 << layerIndex;
            }
            else
            {
                Debug.LogWarning("No se encontró el Layer 'agua'. Créalo en Layers y asígnalo en WaterRespawn2D.");
            }
        }
    }

    void OnTriggerEnter2D(Collider2D other)
    {
        if (IsWaterLayer(other.gameObject.layer))
        {
            ReturnToStart();
        }
    }

    void OnCollisionEnter2D(Collision2D collision)
    {
        if (IsWaterLayer(collision.gameObject.layer))
        {
            ReturnToStart();
        }
    }

    bool IsWaterLayer(int objectLayer)
    {
        return (waterLayer.value & (1 << objectLayer)) != 0;
    }

    public void ReturnToStart()
    {
        Vector3 targetPos = customSpawnPoint != null ? customSpawnPoint.position : startPosition;

        if (rb2d != null)
        {
            rb2d.linearVelocity = Vector2.zero;
            rb2d.angularVelocity = 0f;
            rb2d.position = new Vector2(targetPos.x, targetPos.y);
        }

        transform.position = targetPos;

        if (damageOnWater > 0 && playerHealth != null)
        {
            playerHealth.TakeDamage(damageOnWater);
        }
    }
}