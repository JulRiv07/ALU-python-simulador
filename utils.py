# Conversiones estrictamente binarias, representación en complemento a 2

def decimal_a_bits(valor, n_bits):
    # Manejo del rango con máscara para complemento a 2
    mascara = (1 << n_bits) - 1
    valor_enmascarado = valor & mascara
    bits = []
    for _ in range(n_bits):
        bits.append(valor_enmascarado & 1)
        valor_enmascarado >>= 1
    return bits  # LSB en índice 0


def bits_a_decimal_sin_signo(bits):
    resultado = 0
    for i, b in enumerate(bits):
        if b:
            resultado |= (1 << i)
    return resultado


def bits_a_decimal_con_signo(bits):
    n = len(bits)
    valor = bits_a_decimal_sin_signo(bits)
    # Si el bit de signo está activo, es negativo en complemento a 2
    if bits[n - 1] == 1:
        valor -= (1 << n)
    return valor


def bits_a_str(bits):
    # MSB a la izquierda
    return ''.join(str(b) for b in reversed(bits))


def str_binario_a_bits(cadena, n_bits):
    cadena = cadena.strip()
    if len(cadena) != n_bits:
        raise ValueError(f"Se esperaban {n_bits} bits, se recibieron {len(cadena)}.")
    if any(c not in '01' for c in cadena):
        raise ValueError("La cadena contiene caracteres distintos de 0 y 1.")
    # La cadena viene MSB primero, se invierte para LSB en índice 0
    return [int(c) for c in reversed(cadena)]
