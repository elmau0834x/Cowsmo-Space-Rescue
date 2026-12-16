using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Events;

[RequireComponent(typeof(BoxCollider2D))]
public class BioBloomMachine : MonoBehaviour
{
    [Header("Salud de la Máquina")]
    public int maxHealth = 30; // Con 30 y explosionDamage = 30 del dron, se destruye de 1 impacto
    private int currentHealth;
    private bool isDestroyed = false;

    [Header("Visuales y Destrucción de la Máquina")]
    public GameObject intactVisual;             // Opcional: hijo visual intacto (si es None, oculta los Renderers propios)
    public GameObject destroyedVisual;          // Opcional: modelo roto que queda en escena tras explotar
    public GameObject destroyEffectPrefab;      // Prefab de explosión (puedes usar el mismo de los drones)
    public bool destroyMachineAfterBloom = true;// Elimina el GameObject al terminar el florecimiento (si no hay destroyedVisual)

    [Header("Reverdecimiento del Suelo")]
    public MeshRenderer[] groundRenderers;      // Arrastra aquí los MeshRenderer de los suelos a reverdecer
    public Color bloomGroundTint = new Color(0.45f, 0.85f, 0.45f, 1f);
    public float groundColorDuration = 0.6f;

    [Header("Efecto Bio-Bloom (Reverdecimiento)")]
    public GameObject bioBloomEnvironmentGroup; // Padre con flores, pasto, brotes papercraft ocultos
    public GameObject pollutedEnvironmentGroup; // Padre con elementos secos a ocultar (opcional)
    public GameObject bloomParticlesPrefab;     // Partículas verdes al florecer (opcional)
    public float bloomDelay = 0.25f;            // Pausa tras explotar antes de iniciar el cambio

    [Header("Animación de Aparición y Desaparición")]
    public bool animateBloomGrowth = true;      // Crece suavemente de 0 a su escala original
    public float bloomGrowDuration = 0.45f;
    public bool animatePollutedShrink = true;   // Encoge suavemente a 0 antes de desactivarse
    public float pollutedShrinkDuration = 0.45f;
    public bool shrinkBeforeGrow = false;       // True: primero encoge lo seco y luego florece; False: en paralelo

    [Header("Desbloqueo / Eventos Extra")]
    public GameObject barrierToDisable;         // Barrera o puerta que bloquea el paso a la Nave (opcional)
    public UnityEvent onBioBloomActivated;      // Sonido, cámara o HUD desde el Inspector

    private readonly Dictionary<Transform, Vector3> bloomTargetScales = new Dictionary<Transform, Vector3>();
    private readonly Dictionary<Transform, Vector3> pollutedOriginalScales = new Dictionary<Transform, Vector3>();
    private readonly Dictionary<MeshRenderer, Color> groundStartColors = new Dictionary<MeshRenderer, Color>();

    void Awake()
    {
        currentHealth = maxHealth;

        if (intactVisual != null) intactVisual.SetActive(true);
        if (destroyedVisual != null) destroyedVisual.SetActive(false);

        if (pollutedEnvironmentGroup != null)
        {
            pollutedEnvironmentGroup.SetActive(true);
            CacheScales(pollutedEnvironmentGroup.transform, pollutedOriginalScales, zeroOut: false);
        }

        if (bioBloomEnvironmentGroup != null)
        {
            CacheScales(bioBloomEnvironmentGroup.transform, bloomTargetScales, zeroOut: animateBloomGrowth);
            bioBloomEnvironmentGroup.SetActive(false);
        }

        CacheGroundStartColors();
    }

    void CacheGroundStartColors()
    {
        groundStartColors.Clear();
        if (groundRenderers == null) return;

        foreach (MeshRenderer renderer in groundRenderers)
        {
            if (renderer != null && renderer.material != null && renderer.material.HasProperty("_BaseColor"))
            {
                groundStartColors[renderer] = renderer.material.GetColor("_BaseColor");
            }
        }
    }

    void CacheScales(Transform root, Dictionary<Transform, Vector3> targetDict, bool zeroOut)
    {
        targetDict.Clear();
        foreach (Transform child in root.GetComponentsInChildren<Transform>(true))
        {
            if (child == root) continue;
            targetDict[child] = child.localScale;
            if (zeroOut)
            {
                child.localScale = Vector3.zero;
            }
        }
    }

    public void TakeDamage(int amount)
    {
        if (isDestroyed) return;

        currentHealth -= amount;
        if (currentHealth <= 0)
        {
            TriggerDestroyAndBloom();
        }
    }

    void TriggerDestroyAndBloom()
    {
        if (isDestroyed) return;
        isDestroyed = true;

        if (destroyEffectPrefab != null)
        {
            Instantiate(destroyEffectPrefab, transform.position, Quaternion.identity);
        }

        // Oculta la visual intacta (tanto si es un hijo asignado como si el MeshRenderer está en la raíz)
        if (intactVisual != null)
        {
            intactVisual.SetActive(false);
        }
        else
        {
            foreach (Renderer r in GetComponentsInChildren<Renderer>(true))
            {
                if (destroyedVisual != null && r.transform.IsChildOf(destroyedVisual.transform)) continue;
                r.enabled = false;
            }
        }

        if (destroyedVisual != null)
        {
            destroyedVisual.SetActive(true);
        }

        // Desactiva todos los colliders 2D de la máquina para liberar el paso al instante
        foreach (Collider2D col in GetComponentsInChildren<Collider2D>(true))
        {
            col.enabled = false;
        }

        StartCoroutine(ActivateBioBloomRoutine());
    }

    IEnumerator ActivateBioBloomRoutine()
    {
        yield return new WaitForSeconds(bloomDelay);

        Coroutine shrinkRoutine = null;
        Coroutine growRoutine = null;
        Coroutine groundRoutine = StartCoroutine(TintGroundToGreen());

        if (shrinkBeforeGrow)
        {
            if (pollutedEnvironmentGroup != null)
            {
                yield return StartCoroutine(HidePollutedGroup());
            }

            if (bioBloomEnvironmentGroup != null)
            {
                yield return StartCoroutine(ShowBioBloomGroup());
            }
        }
        else
        {
            if (pollutedEnvironmentGroup != null)
            {
                shrinkRoutine = StartCoroutine(HidePollutedGroup());
            }

            if (bioBloomEnvironmentGroup != null)
            {
                growRoutine = StartCoroutine(ShowBioBloomGroup());
            }

            if (shrinkRoutine != null) yield return shrinkRoutine;
            if (growRoutine != null) yield return growRoutine;
        }

        if (groundRoutine != null) yield return groundRoutine;

        if (bloomParticlesPrefab != null)
        {
            Instantiate(bloomParticlesPrefab, transform.position, Quaternion.identity);
        }

        if (barrierToDisable != null)
        {
            barrierToDisable.SetActive(false);
        }

        onBioBloomActivated?.Invoke();

        // Se destruye al final de la corrutina para no cortar las animaciones de flora y suelo
        if (destroyMachineAfterBloom && destroyedVisual == null)
        {
            Destroy(gameObject);
        }
    }

    IEnumerator HidePollutedGroup()
    {
        if (animatePollutedShrink && pollutedOriginalScales.Count > 0)
        {
            float elapsed = 0f;

            while (elapsed < pollutedShrinkDuration)
            {
                elapsed += Time.deltaTime;
                float t = Mathf.Clamp01(elapsed / pollutedShrinkDuration);
                float smoothT = Mathf.SmoothStep(0f, 1f, t);

                foreach (KeyValuePair<Transform, Vector3> kvp in pollutedOriginalScales)
                {
                    if (kvp.Key != null)
                    {
                        kvp.Key.localScale = Vector3.LerpUnclamped(kvp.Value, Vector3.zero, smoothT);
                    }
                }

                yield return null;
            }

            foreach (KeyValuePair<Transform, Vector3> kvp in pollutedOriginalScales)
            {
                if (kvp.Key != null)
                {
                    kvp.Key.localScale = Vector3.zero;
                }
            }
        }

        pollutedEnvironmentGroup.SetActive(false);
    }

    IEnumerator TintGroundToGreen()
    {
        if (groundRenderers == null || groundRenderers.Length == 0) yield break;

        float duration = Mathf.Max(0.01f, groundColorDuration);
        float elapsed = 0f;

        while (elapsed < duration)
        {
            elapsed += Time.deltaTime;
            float smoothT = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(elapsed / duration));

            foreach (MeshRenderer renderer in groundRenderers)
            {
                if (renderer != null && renderer.material != null && renderer.material.HasProperty("_BaseColor"))
                {
                    Color startColor = groundStartColors.TryGetValue(renderer, out Color cached)
                        ? cached
                        : renderer.material.GetColor("_BaseColor");

                    renderer.material.SetColor("_BaseColor", Color.Lerp(startColor, bloomGroundTint, smoothT));
                }
            }

            yield return null;
        }

        foreach (MeshRenderer renderer in groundRenderers)
        {
            if (renderer != null && renderer.material != null && renderer.material.HasProperty("_BaseColor"))
            {
                renderer.material.SetColor("_BaseColor", bloomGroundTint);
            }
        }
    }

    IEnumerator ShowBioBloomGroup()
    {
        bioBloomEnvironmentGroup.SetActive(true);

        if (animateBloomGrowth && bloomTargetScales.Count > 0)
        {
            float elapsed = 0f;

            while (elapsed < bloomGrowDuration)
            {
                elapsed += Time.deltaTime;
                float t = Mathf.Clamp01(elapsed / bloomGrowDuration);
                float smoothT = Mathf.SmoothStep(0f, 1f, t);

                foreach (KeyValuePair<Transform, Vector3> kvp in bloomTargetScales)
                {
                    if (kvp.Key != null)
                    {
                        kvp.Key.localScale = Vector3.LerpUnclamped(Vector3.zero, kvp.Value, smoothT);
                    }
                }

                yield return null;
            }

            foreach (KeyValuePair<Transform, Vector3> kvp in bloomTargetScales)
            {
                if (kvp.Key != null)
                {
                    kvp.Key.localScale = kvp.Value;
                }
            }
        }
    }
}