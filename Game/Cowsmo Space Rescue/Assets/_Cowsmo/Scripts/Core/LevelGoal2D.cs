using System.Collections;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.SceneManagement;

[RequireComponent(typeof(BoxCollider2D))]
public class LevelGoal2D : MonoBehaviour
{
    [Header("Panel de Victoria / Cierre de Nivel")]
    public GameObject victoryPanel;         // Panel dentro de CanvasHUD (empieza desactivado)
    public bool pauseGameOnFinish = true;   // Congela el juego al mostrar el panel
    public float finishDelay = 0.25f;       // Pausa breve antes de abrir el panel

    [Header("Cambio Directo de Escena (Opcional)")]
    public bool loadNextSceneDirectly = false;
    public string nextSceneName = "";

    [Header("Audio y Efectos (Opcional)")]
    public AudioClip victoryClip;
    public GameObject victoryEffectPrefab;
    public UnityEvent onLevelCompleted;

    private bool isCompleted = false;

    void Awake()
    {
        BoxCollider2D col = GetComponent<BoxCollider2D>();
        if (col != null) col.isTrigger = true;

        if (victoryPanel != null)
        {
            victoryPanel.SetActive(false);
        }
    }

    void OnTriggerEnter2D(Collider2D other)
    {
        if (isCompleted) return;

        if (other.CompareTag("Player") || other.GetComponentInParent<PlayerHealth>() != null)
        {
            isCompleted = true;
            StartCoroutine(FinishLevelRoutine(other.gameObject));
        }
    }

    IEnumerator FinishLevelRoutine(GameObject playerObj)
    {
        Rigidbody2D rb2d = playerObj.GetComponentInParent<Rigidbody2D>();
        if (rb2d != null)
        {
            rb2d.linearVelocity = Vector2.zero;
        }

        if (victoryEffectPrefab != null)
        {
            Instantiate(victoryEffectPrefab, transform.position, Quaternion.identity);
        }

        if (GameSceneManager.Instance != null)
        {
            if (victoryClip != null)
            {
                GameSceneManager.Instance.PlaySFX(victoryClip);
            }
            GameSceneManager.Instance.allowPause = false;
        }

        onLevelCompleted?.Invoke();

        if (finishDelay > 0f)
        {
            yield return new WaitForSeconds(finishDelay);
        }

        if (loadNextSceneDirectly && !string.IsNullOrEmpty(nextSceneName))
        {
            Time.timeScale = 1f;
            SceneManager.LoadScene(nextSceneName);
            yield break;
        }

        if (victoryPanel != null)
        {
            victoryPanel.SetActive(true);
        }

        if (pauseGameOnFinish)
        {
            Time.timeScale = 0f;
        }
    }
}