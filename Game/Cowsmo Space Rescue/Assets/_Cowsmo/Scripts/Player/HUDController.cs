using TMPro;
using UnityEngine;

public class HUDController : MonoBehaviour
{
    [Header("Referencias UI")]
    public TextMeshProUGUI energyText;
    public GameObject hintPanel;
    public TextMeshProUGUI hintText;

    [Header("Configuración del Ítem")]
    public string energyItemID = "energy";
    public int targetEnergy = 0; // 0 = muestra "0"; >0 = muestra "0 / 5"
    public float initialHintDuration = 8f;

    private int currentEnergy = 0;
    private float hintTimer = 0f;

    void Start()
    {
        UpdateEnergyDisplay(0);

        if (hintPanel != null)
        {
            hintTimer = initialHintDuration;
            hintPanel.SetActive(initialHintDuration > 0f);
        }
    }

    void Update()
    {
        if (hintPanel != null && hintPanel.activeSelf && hintTimer > 0f)
        {
            hintTimer -= Time.deltaTime;
            if (hintTimer <= 0f)
            {
                hintPanel.SetActive(false);
            }
        }
    }

    public void AddEnergy(int amount)
    {
        currentEnergy += amount;
        UpdateEnergyDisplay(currentEnergy);
    }

    public void SetEnergy(int total)
    {
        currentEnergy = total;
        UpdateEnergyDisplay(currentEnergy);
    }

    private void UpdateEnergyDisplay(int value)
    {
        if (energyText == null) return;

        energyText.text = targetEnergy > 0 ? $"{value} / {targetEnergy}" : value.ToString();
    }

    public void ShowHint(string message, float duration = 3f)
    {
        if (hintPanel == null || hintText == null) return;
        hintText.text = message;
        hintTimer = duration;
        hintPanel.SetActive(true);
    }
}