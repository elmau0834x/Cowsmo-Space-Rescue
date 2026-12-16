using UnityEngine;

[RequireComponent(typeof(Collider))]
public class Collectible : MonoBehaviour
{
    
    [Header("Configuración del Ítem")]
    public string itemID = "energy"; // Identificador para el inventario y base de datos
    public int quantity = 1;

    void Awake()
    {
        // Asegurarnos de que el collider 2D funcione como un sensor (Trigger)
        Collider col = GetComponent<Collider>();
        col.isTrigger = true;
    }

    void OnTriggerEnter(Collider other)
    {
        // Verificamos que el objeto que choca sea el jugador
        if (other.CompareTag("Player"))
        {
            // Buscamos el componente de inventario en el jugador
            PlayerInventory inventory = other.GetComponent<PlayerInventory>();
            if (inventory != null)
            {
                inventory.AddCollectible(itemID, quantity);
            }

            // Efecto visual o sonido de recolección (opcional aquí)
            
            // Destruimos el coleccionable de la escena
            Destroy(gameObject);
        }
    }
}
