using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

public class GameSceneManager : MonoBehaviour
{
    public static GameSceneManager Instance { get; private set; }

    [Header("Canvas y Paneles")]
    public GameObject hudCanvas;
    public GameObject pausePanel;
    public GameObject controlsHintPanel;
    public float hintAutoHideSeconds = 5f;

    [Header("Música y Audio")]
    public AudioSource musicSource;
    public AudioSource sfxSource;
    public AudioClip normalMusic;
    public AudioClip bioBloomMusic; // Opcional: cambia de música al activar Bio-Bloom

    [Header("Controles de Volumen UI (Opcional)")]
    public Slider masterVolumeSlider;
    public Slider musicVolumeSlider;
    public Slider sfxVolumeSlider;
    public Image muteButtonImage;      // Arrastra aquí el botón o su componente Image
    public Sprite soundOnSprite;       // Sprite cuando hay sonido
    public Sprite soundOffSprite;      // Sprite cuando está muteado

    [Header("Estado")]
    public bool allowPause = true;
    private bool isPaused = false;
    private bool isMuted = false;

    private const string MASTER_VOL_KEY = "MasterVolume";
    private const string MUSIC_VOL_KEY = "MusicVolume";
    private const string SFX_VOL_KEY = "SFXVolume";
    private const string MUTE_KEY = "IsMuted";

    void Awake()
    {
        if (Instance != null && Instance != this)
        {
            Destroy(gameObject);
            return;
        }
        Instance = this;
        Time.timeScale = 1f;

        LoadAudioSettings();
    }

    void Start()
    {
        if (hudCanvas != null) hudCanvas.SetActive(true);
        if (pausePanel != null) pausePanel.SetActive(false);

        SyncAudioUI();

        if (normalMusic != null)
        {
            PlayMusic(normalMusic);
        }

        if (controlsHintPanel != null && hintAutoHideSeconds > 0f)
        {
            StartCoroutine(HideHintAfterDelay());
        }
    }

    void Update()
    {
        if (!allowPause) return;

        if (Keyboard.current != null && Keyboard.current.escapeKey.wasPressedThisFrame)
        {
            TogglePause();
        }
    }

    public void TogglePause()
    {
        if (pausePanel == null) return;

        isPaused = !isPaused;
        pausePanel.SetActive(isPaused);
        Time.timeScale = isPaused ? 0f : 1f;
    }

    public void ResumeGame()
    {
        if (!isPaused) return;
        TogglePause();
    }

    public void RestartLevel()
    {
        Time.timeScale = 1f;
        Scene current = SceneManager.GetActiveScene();
        SceneManager.LoadScene(current.buildIndex);
    }

    public void LoadSceneByName(string sceneName)
    {
        Time.timeScale = 1f;
        SceneManager.LoadScene(sceneName);
    }

    public void QuitGame()
    {
        Time.timeScale = 1f;
        Application.Quit();

#if UNITY_EDITOR
        UnityEditor.EditorApplication.isPlaying = false;
#endif
    }

    public void PlayMusic(AudioClip clip)
    {
        if (musicSource == null || clip == null) return;
        if (musicSource.clip == clip && musicSource.isPlaying) return;

        musicSource.clip = clip;
        musicSource.loop = true;
        musicSource.Play();
    }

    public void PlaySFX(AudioClip clip, float volumeScale = 1f)
    {
        if (sfxSource == null || clip == null) return;
        sfxSource.PlayOneShot(clip, volumeScale);
    }

    // Puedes llamarlo desde el UnityEvent "On Bio Bloom Activated" de BioBloomMachine
    public void OnBioBloomActivated()
    {
        if (bioBloomMusic != null)
        {
            PlayMusic(bioBloomMusic);
        }
    }

    // --- CONTROL DE VOLUMEN Y SILENCIO ---

    public void SetMasterVolume(float volume)
    {
        volume = Mathf.Clamp01(volume);
        AudioListener.volume = isMuted ? 0f : volume;
        PlayerPrefs.SetFloat(MASTER_VOL_KEY, volume);
        PlayerPrefs.Save();
    }

    public void SetMusicVolume(float volume)
    {
        volume = Mathf.Clamp01(volume);
        if (musicSource != null)
        {
            musicSource.volume = volume;
        }
        PlayerPrefs.SetFloat(MUSIC_VOL_KEY, volume);
        PlayerPrefs.Save();
    }

    public void SetSFXVolume(float volume)
    {
        volume = Mathf.Clamp01(volume);
        if (sfxSource != null)
        {
            sfxSource.volume = volume;
        }
        PlayerPrefs.SetFloat(SFX_VOL_KEY, volume);
        PlayerPrefs.Save();
    }

    public void ToggleMute()
    {
        SetMute(!isMuted);
    }

    public void SetMute(bool mute)
    {
        isMuted = mute;
        float savedMaster = PlayerPrefs.GetFloat(MASTER_VOL_KEY, 1f);
        AudioListener.volume = isMuted ? 0f : savedMaster;

        if (musicSource != null) musicSource.mute = isMuted;
        if (sfxSource != null) sfxSource.mute = isMuted;

        PlayerPrefs.SetInt(MUTE_KEY, isMuted ? 1 : 0);
        PlayerPrefs.Save();
        UpdateMuteIcon();
    }

    public bool IsMuted()
    {
        return isMuted;
    }

    void LoadAudioSettings()
    {
        float masterVol = PlayerPrefs.GetFloat(MASTER_VOL_KEY, 1f);
        float musicVol = PlayerPrefs.GetFloat(MUSIC_VOL_KEY, 1f);
        float sfxVol = PlayerPrefs.GetFloat(SFX_VOL_KEY, 1f);
        isMuted = PlayerPrefs.GetInt(MUTE_KEY, 0) == 1;

        AudioListener.volume = isMuted ? 0f : masterVol;

        if (musicSource != null)
        {
            musicSource.volume = musicVol;
            musicSource.mute = isMuted;
        }

        if (sfxSource != null)
        {
            sfxSource.volume = sfxVol;
            sfxSource.mute = isMuted;
        }
    }

    void SyncAudioUI()
    {
        if (masterVolumeSlider != null)
            masterVolumeSlider.SetValueWithoutNotify(PlayerPrefs.GetFloat(MASTER_VOL_KEY, 1f));

        if (musicVolumeSlider != null)
            musicVolumeSlider.SetValueWithoutNotify(PlayerPrefs.GetFloat(MUSIC_VOL_KEY, 1f));

        if (sfxVolumeSlider != null)
            sfxVolumeSlider.SetValueWithoutNotify(PlayerPrefs.GetFloat(SFX_VOL_KEY, 1f));

        UpdateMuteIcon();
    }

    void UpdateMuteIcon()
    {
        if (muteButtonImage == null) return;

        if (isMuted && soundOffSprite != null)
        {
            muteButtonImage.sprite = soundOffSprite;
        }
        else if (!isMuted && soundOnSprite != null)
        {
            muteButtonImage.sprite = soundOnSprite;
        }
    }

    IEnumerator HideHintAfterDelay()
    {
        yield return new WaitForSeconds(hintAutoHideSeconds);
        if (controlsHintPanel != null)
        {
            controlsHintPanel.SetActive(false);
        }
    }
}