using System.Collections;
using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

public class ControlsTutorialGate : MonoBehaviour
{
    public enum ControlActionType
    {
        Move,
        Jump,
        Magnet
    }

    [System.Serializable]
    public class TutorialStep
    {
        public ControlActionType actionType;
        public string promptText = "Muévete con A / D o Flechas";
        public Sprite stepSprite;          // Arrastra aquí el Sprite de este paso desde tu carpeta Imagenes
        public Sprite completedSprite;     // Opcional: Sprite al completar este paso
        public bool enabled = true;
    }

    [Header("Panel y Textos")]
    public GameObject controlsPanel;
    public TMP_Text singlePromptText;          // Arrastra IndicacionText
    public TMP_Text stepCounterText;           // Arrastra PasoContadorText

    [Header("Imagen y Sprites (Acepta Sprites)")]
    public Image targetUIImage;                // Arrastra aquí el objeto Image del Canvas (ej. Cow)
    public SpriteRenderer targetSpriteRenderer;// Opcional: si usas un SpriteRenderer en escena en lugar de Canvas
    public Sprite defaultSprite;               // Arrastra aquí el Sprite base (ej. Moo-ry) para que nunca desaparezca
    public bool hideImageIfNoSprite = false;   // Desmarcado para mantener la vaca siempre visible

    [Header("Bloqueo del Jugador")]
    public MonoBehaviour playerMovementScript; // Arrastra PlayerController3D de Moo-ry
    public Rigidbody2D playerRb2D;             // Arrastra Moo-ry para frenar su inercia
    public MagnetGun magnetGunScript;          // Opcional: bloquea el imán hasta llegar a su paso

    [Header("Pasos Secuenciales (Despliega para asignar Sprites)")]
    public List<TutorialStep> steps = new List<TutorialStep>()
    {
        new TutorialStep { actionType = ControlActionType.Move, promptText = "Muévete con A / D o Flechas", enabled = true },
        new TutorialStep { actionType = ControlActionType.Jump, promptText = "Salta con Espacio", enabled = true },
        new TutorialStep { actionType = ControlActionType.Magnet, promptText = "Usa la pistola magnética con E", enabled = true }
    };

    [Header("Tiempos, Texto y Colores")]
    public float stepCompleteDelay = 0.45f;
    public string completedPrefix = "[OK] ";  // Evita caracteres Unicode no soportados por LiberationSans SDF
    public Color pendingColor = Color.white;
    public Color completedColor = new Color(0.35f, 0.95f, 0.45f, 1f);

    [Header("Audio Opcional")]
    public AudioClip stepCompleteClip;
    public AudioClip allCompletedClip;

    private readonly List<TutorialStep> activeSteps = new List<TutorialStep>();
    private int currentStepIndex = 0;
    private bool isTransitioningStep = false;
    private bool isUnlocked = false;
    private bool wasPauseAllowed = true;

    void Start()
    {
        // Si no asignaste Default Sprite, guarda automáticamente el sprite que ya tenga Cow en el Canvas
        if (defaultSprite == null)
        {
            if (targetUIImage != null && targetUIImage.sprite != null)
                defaultSprite = targetUIImage.sprite;
            else if (targetSpriteRenderer != null && targetSpriteRenderer.sprite != null)
                defaultSprite = targetSpriteRenderer.sprite;
        }

        activeSteps.Clear();
        foreach (TutorialStep step in steps)
        {
            if (step != null && step.enabled)
            {
                activeSteps.Add(step);
            }
        }

        if (activeSteps.Count == 0)
        {
            UnlockPlayer();
            return;
        }

        if (controlsPanel != null)
        {
            controlsPanel.SetActive(true);
        }

        if (playerMovementScript != null)
        {
            playerMovementScript.enabled = false;
        }

        if (playerRb2D != null)
        {
            playerRb2D.linearVelocity = Vector2.zero;
        }

        if (magnetGunScript != null)
        {
            magnetGunScript.enabled = false;
        }

        if (GameSceneManager.Instance != null)
        {
            wasPauseAllowed = GameSceneManager.Instance.allowPause;
            GameSceneManager.Instance.allowPause = false;
        }

        ShowCurrentStep();
    }

    void Update()
    {
        if (isUnlocked || isTransitioningStep || Keyboard.current == null) return;

        if (playerRb2D != null)
        {
            playerRb2D.linearVelocity = new Vector2(0f, playerRb2D.linearVelocity.y);
        }

        TutorialStep currentStep = activeSteps[currentStepIndex];

        if (IsStepInputPressed(currentStep.actionType))
        {
            StartCoroutine(AdvanceStepRoutine(currentStep));
        }
    }

    bool IsStepInputPressed(ControlActionType action)
    {
        switch (action)
        {
            case ControlActionType.Move:
                return Keyboard.current.aKey.wasPressedThisFrame ||
                       Keyboard.current.dKey.wasPressedThisFrame ||
                       Keyboard.current.leftArrowKey.wasPressedThisFrame ||
                       Keyboard.current.rightArrowKey.wasPressedThisFrame;

            case ControlActionType.Jump:
                return Keyboard.current.spaceKey.wasPressedThisFrame;

            case ControlActionType.Magnet:
                return Keyboard.current.eKey.wasPressedThisFrame;

            default:
                return false;
        }
    }

    void ShowCurrentStep()
    {
        TutorialStep step = activeSteps[currentStepIndex];

        if (singlePromptText != null)
        {
            singlePromptText.text = step.promptText;
            singlePromptText.color = pendingColor;
        }

        if (stepCounterText != null)
        {
            stepCounterText.text = $"{currentStepIndex + 1} / {activeSteps.Count}";
        }

        ApplySprite(step.stepSprite != null ? step.stepSprite : defaultSprite);

        if (magnetGunScript != null)
        {
            magnetGunScript.enabled = (step.actionType == ControlActionType.Magnet);
        }
    }

    void ApplySprite(Sprite spriteToShow)
    {
        if (targetUIImage != null)
        {
            if (spriteToShow != null)
            {
                targetUIImage.sprite = spriteToShow;
                targetUIImage.gameObject.SetActive(true);
            }
            else if (hideImageIfNoSprite)
            {
                targetUIImage.gameObject.SetActive(false);
            }
        }

        if (targetSpriteRenderer != null)
        {
            if (spriteToShow != null)
            {
                targetSpriteRenderer.sprite = spriteToShow;
                targetSpriteRenderer.gameObject.SetActive(true);
            }
            else if (hideImageIfNoSprite)
            {
                targetSpriteRenderer.gameObject.SetActive(false);
            }
        }
    }

    IEnumerator AdvanceStepRoutine(TutorialStep completedStep)
    {
        isTransitioningStep = true;

        if (singlePromptText != null)
        {
            singlePromptText.text = completedPrefix + completedStep.promptText;
            singlePromptText.color = completedColor;
        }

        if (completedStep.completedSprite != null)
        {
            ApplySprite(completedStep.completedSprite);
        }

        bool isLastStep = (currentStepIndex + 1 >= activeSteps.Count);

        if (GameSceneManager.Instance != null)
        {
            AudioClip clipToPlay = (isLastStep && allCompletedClip != null) ? allCompletedClip : stepCompleteClip;
            if (clipToPlay != null)
            {
                GameSceneManager.Instance.PlaySFX(clipToPlay);
            }
        }

        if (stepCompleteDelay > 0f)
        {
            yield return new WaitForSeconds(stepCompleteDelay);
        }

        currentStepIndex++;

        if (currentStepIndex < activeSteps.Count)
        {
            isTransitioningStep = false;
            ShowCurrentStep();
        }
        else
        {
            UnlockPlayer();
        }
    }

    public void UnlockPlayer()
    {
        isUnlocked = true;
        isTransitioningStep = false;

        if (controlsPanel != null)
        {
            controlsPanel.SetActive(false);
        }

        if (playerMovementScript != null)
        {
            playerMovementScript.enabled = true;
        }

        if (magnetGunScript != null)
        {
            magnetGunScript.enabled = true;
        }

        if (GameSceneManager.Instance != null)
        {
            GameSceneManager.Instance.allowPause = wasPauseAllowed;
        }
    }
}