using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

[RequireComponent(typeof(RectTransform))]
public class UIButtonHoverScale : MonoBehaviour, IPointerEnterHandler, IPointerExitHandler, IPointerDownHandler, IPointerUpHandler
{
    [Header("Escala al Pasar el Cursor")]
    public float hoverScale = 1.12f;      // 1.12 = crece un 12%
    public float pressedScale = 0.95f;    // Se encoge ligeramente al hacer clic
    public float smoothSpeed = 14f;       // Rapidez de la transición

    [Header("Sonido Opcional")]
    public AudioClip hoverSound;          // Clip corto al pasar el mouse (opcional)

    private Vector3 baseScale;
    private Vector3 targetScale;
    private Selectable selectable;
    private bool isHovered = false;

    void Awake()
    {
        baseScale = transform.localScale;
        targetScale = baseScale;
        selectable = GetComponent<Selectable>();
    }

    void OnEnable()
    {
        // Reinicia el tamaño al abrir el panel para que no quede grande si se cerró estando encima
        isHovered = false;
        targetScale = baseScale;
        transform.localScale = baseScale;
    }

    void Update()
    {
        transform.localScale = Vector3.Lerp(transform.localScale, targetScale, Time.unscaledDeltaTime * smoothSpeed);
    }

    public void OnPointerEnter(PointerEventData eventData)
    {
        if (selectable != null && !selectable.interactable) return;

        isHovered = true;
        targetScale = baseScale * hoverScale;

        if (hoverSound != null && GameSceneManager.Instance != null)
        {
            GameSceneManager.Instance.PlaySFX(hoverSound);
        }
    }

    public void OnPointerExit(PointerEventData eventData)
    {
        isHovered = false;
        targetScale = baseScale;
    }

    public void OnPointerDown(PointerEventData eventData)
    {
        if (selectable != null && !selectable.interactable) return;
        targetScale = baseScale * pressedScale;
    }

    public void OnPointerUp(PointerEventData eventData)
    {
        if (selectable != null && !selectable.interactable) return;
        targetScale = isHovered ? baseScale * hoverScale : baseScale;
    }
}