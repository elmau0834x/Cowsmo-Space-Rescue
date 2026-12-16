using UnityEngine;
using UnityEngine.InputSystem;

[RequireComponent(typeof(Rigidbody2D))]
public class PlayerController3D : MonoBehaviour
{
    [Header("Movimiento")]
    public float moveSpeed = 7f;
    public float jumpForce = 6.5f;

    [Header("Detección de Suelo")]
    public Transform groundCheck;
    public LayerMask groundLayer;
    public float checkRadius = 0.25f;

    private Rigidbody2D rb;
    public Animator anim;
    private float horizontalInput;
    private bool isGrounded;
    private bool wasGrounded;
    private bool facingRight = true;
    private float fixedZPosition;

    private bool hasWalkParam;
    private bool hasGroundedParam;
    private bool hasJumpParam;

    void Start()
    {
        rb = GetComponent<Rigidbody2D>();
        if (anim == null) anim = GetComponentInChildren<Animator>();
        fixedZPosition = transform.position.z;
        rb.constraints = RigidbodyConstraints2D.FreezeRotation;

        CacheAnimatorParameters();
    }

    void CacheAnimatorParameters()
    {
        if (anim == null) return;

        foreach (AnimatorControllerParameter param in anim.parameters)
        {
            if (param.name == "walk" && param.type == AnimatorControllerParameterType.Float)
                hasWalkParam = true;
            else if (param.name == "IsGrounded" && param.type == AnimatorControllerParameterType.Bool)
                hasGroundedParam = true;
            else if (param.name == "Jump" && param.type == AnimatorControllerParameterType.Trigger)
                hasJumpParam = true;
        }
    }

    void Update()
    {
        // 1. Lectura compatible con el nuevo Input System (Teclas A/D o Flechas)
        horizontalInput = 0f;
        if (Keyboard.current != null)
        {
            if (Keyboard.current.aKey.isPressed || Keyboard.current.leftArrowKey.isPressed) horizontalInput = -1f;
            if (Keyboard.current.dKey.isPressed || Keyboard.current.rightArrowKey.isPressed) horizontalInput = 1f;
        }

        // 2. Detección de suelo en 2D
        wasGrounded = isGrounded;
        if (groundCheck != null)
        {
            isGrounded = Physics2D.OverlapCircle(groundCheck.position, checkRadius, groundLayer);
        }

        // Limpia el trigger de salto al aterrizar para evitar repeticiones
        if (isGrounded && !wasGrounded && anim != null && hasJumpParam)
        {
            anim.ResetTrigger("Jump");
        }

        // 3. Salto (Tecla Espacio)
        if (Keyboard.current != null && Keyboard.current.spaceKey.wasPressedThisFrame && isGrounded)
        {
            rb.linearVelocity = new Vector2(rb.linearVelocity.x, jumpForce);
            if (anim != null && hasJumpParam)
            {
                anim.SetTrigger("Jump");
            }
        }

        // 4. Actualizar parámetros del Animator
        UpdateAnimations();

        FlipModel();
    }

    void FixedUpdate()
    {
        rb.linearVelocity = new Vector2(horizontalInput * moveSpeed, rb.linearVelocity.y);

        if (transform.position.z != fixedZPosition)
        {
            Vector3 pos = transform.position;
            pos.z = fixedZPosition;
            transform.position = pos;
        }
    }

    void UpdateAnimations()
    {
        if (anim == null) return;

        if (hasWalkParam)
            anim.SetFloat("walk", Mathf.Abs(horizontalInput));

        if (hasGroundedParam)
            anim.SetBool("IsGrounded", isGrounded);
    }

    void FlipModel()
    {
        if ((horizontalInput > 0 && !facingRight) || (horizontalInput < 0 && facingRight))
        {
            facingRight = !facingRight;
            transform.Rotate(0f, 180f, 0f);
        }
    }

    void OnDrawGizmosSelected()
    {
        if (groundCheck != null)
        {
            Gizmos.color = Color.cyan;
            Gizmos.DrawWireSphere(groundCheck.position, checkRadius);
        }
    }
}