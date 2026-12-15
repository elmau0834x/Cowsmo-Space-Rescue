using UnityEngine;

[RequireComponent(typeof(RectTransform))]
public class UIFloatingEffect : MonoBehaviour
{
    [Header("Movimiento Vertical (Flotación)")]
    public float amplitude = 15f;       // Qué tantos píxeles sube y baja
    public float frequency = 2f;        // Velocidad del movimiento

    [Header("Inclinación Opcional (Gravedad Cero)")]
    public float tiltAngle = 3f;        // Grados de balanceo suave (pon 0 si no quieres que rote)
    public float tiltFrequency = 1.3f;

    [Header("Opciones")]
    public bool useUnscaledTime = true; // Mantiene el efecto activo aunque el juego esté pausado

    private RectTransform rectTransform;
    private Vector2 initialAnchoredPos;
    private Quaternion initialRotation;

    void Awake()
    {
        rectTransform = GetComponent<RectTransform>();
        initialAnchoredPos = rectTransform.anchoredPosition;
        initialRotation = rectTransform.localRotation;
    }

    void OnEnable()
    {
        if (rectTransform != null)
        {
            rectTransform.anchoredPosition = initialAnchoredPos;
            rectTransform.localRotation = initialRotation;
        }
    }

    void Update()
    {
        float t = useUnscaledTime ? Time.unscaledTime : Time.time;

        // Desplazamiento suave arriba y abajo en píxeles de UI
        float offsetY = Mathf.Sin(t * frequency) * amplitude;
        rectTransform.anchoredPosition = new Vector2(initialAnchoredPos.x, initialAnchoredPos.y + offsetY);

        // Balanceo ligero opcional (ideal para temática espacial)
        if (tiltAngle != 0f)
        {
            float zRotation = Mathf.Sin(t * tiltFrequency) * tiltAngle;
            rectTransform.localRotation = initialRotation * Quaternion.Euler(0f, 0f, zRotation);
        }
    }
}