using UnityEngine;

public class EnemyThrowable3D : MonoBehaviour, IThrowableEnemy
{
    public int impactDamage = 25;
    public float minImpactSpeed = 4f;
    public GameObject explosionPrefab;

    private bool isHeld = false;
    private bool isLaunched = false;

    public void OnGrabbedByMagnet()
    {
        isHeld = true;
        isLaunched = false;
    }

    public void OnLaunched(Vector3 launchImpulse)
    {
        isHeld = false;
        isLaunched = true;
    }

    void OnCollisionEnter(Collision collision)
    {
        if (!isLaunched || isHeld) return;

        // Evita detonar al rozar al jugador justo al soltar
        if (collision.gameObject.CompareTag("Player")) return;

        if (collision.relativeVelocity.magnitude >= minImpactSpeed)
        {
            // Si chocó con otro enemigo, aplica daño si tiene un componente de vida/enemigo
            EnemyThrowable3D otherEnemy = collision.gameObject.GetComponentInParent<EnemyThrowable3D>();
            if (otherEnemy != null && otherEnemy != this)
            {
                otherEnemy.TakeDamage(impactDamage);
            }

            ExplodeOrBreak();
        }
    }

    public void TakeDamage(int amount)
    {
        ExplodeOrBreak();
    }

    void ExplodeOrBreak()
    {
        isLaunched = false;

        if (explosionPrefab != null)
        {
            Instantiate(explosionPrefab, transform.position, Quaternion.identity);
        }

        Destroy(gameObject);
    }
}