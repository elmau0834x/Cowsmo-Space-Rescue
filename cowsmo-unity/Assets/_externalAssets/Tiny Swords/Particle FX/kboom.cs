using UnityEngine;

public class AutoDestroyEffect : MonoBehaviour
{
    public float lifetime = 0.5f; // Duración aproximada de tu animación en segundos

    void Start()
    {
        Destroy(gameObject, lifetime);
    }
}