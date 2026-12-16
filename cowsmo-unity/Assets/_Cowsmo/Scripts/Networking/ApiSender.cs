using UnityEngine;

/// <summary>
/// Legacy placeholder retained for scene/script compatibility.
/// The current backend requires an authenticated, versioned progress contract;
/// this component does not submit synthetic or unauthenticated progress.
/// </summary>
public class ApiSender : MonoBehaviour
{
    public void SendGameProgress(string playerId, int acto, System.Collections.Generic.Dictionary<string, int> scrap, int time, int integrity)
    {
        Debug.LogWarning(
            "Unity progress synchronization is not configured. No progress was sent to the API."
        );
    }
}
