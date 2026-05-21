import os
from alu import ALU
from utils import (
    decimal_a_bits,
    bits_a_decimal_con_signo,
    bits_a_decimal_sin_signo,
    bits_a_str,
    str_binario_a_bits,
)


def limpiar():
    os.system('cls' if os.name == 'nt' else 'clear')


def separador(char='-', ancho=50):
    print(char * ancho)


def menu_bits():
    limpiar()
    separador('=')
    print("        SIMULADOR DE ALU — Selección de bits")
    separador('=')
    print("  [1]  2  bits")
    print("  [2]  4  bits")
    print("  [3]  8  bits")
    print("  [4]  16 bits")
    separador()
    opcion = input("  Seleccione el tamaño de palabra: ").strip()
    mapa = {'1': 2, '2': 4, '3': 8, '4': 16}
    if opcion not in mapa:
        print("  Opción inválida.")
        input("  Presione Enter para continuar...")
        return menu_bits()
    return mapa[opcion]


def leer_operando(nombre, n_bits):
    separador()
    print(f"  Ingrese operando {nombre}")
    print("  [D] Decimal con signo")
    print("  [B] Binario (complemento a 2, MSB primero)")
    separador()
    modo = input("  Modo de entrada: ").strip().upper()

    rango_min = -(1 << (n_bits - 1))
    rango_max = (1 << (n_bits - 1)) - 1

    if modo == 'D':
        try:
            val = int(input(f"  Valor decimal [{rango_min}, {rango_max}]: ").strip())
        except ValueError:
            print("  Entrada inválida.")
            input("  Presione Enter...")
            return leer_operando(nombre, n_bits)
        if val < rango_min or val > rango_max:
            print(f"  Fuera de rango para {n_bits} bits con signo.")
            input("  Presione Enter...")
            return leer_operando(nombre, n_bits)
        return decimal_a_bits(val, n_bits)

    elif modo == 'B':
        cadena = input(f"  Cadena de {n_bits} bits (MSB primero): ").strip()
        try:
            return str_binario_a_bits(cadena, n_bits)
        except ValueError as e:
            print(f"  Error: {e}")
            input("  Presione Enter...")
            return leer_operando(nombre, n_bits)

    else:
        print("  Opción inválida.")
        input("  Presione Enter...")
        return leer_operando(nombre, n_bits)


def menu_operacion(n_bits):
    separador()
    print("  Operaciones disponibles:")
    operaciones = [
        ('1', 'ADD', 'Suma'),
        ('2', 'SUB', 'Resta (complemento a 2)'),
        ('3', 'AND', 'AND bit a bit'),
        ('4', 'OR',  'OR  bit a bit'),
        ('5', 'XOR', 'XOR bit a bit'),
        ('6', 'SHL', 'Shift Left  (A << 1)'),
        ('7', 'SHR', 'Shift Right (A >> 1)'),
    ]
    for key, cod, desc in operaciones:
        print(f"  [{key}]  {cod:<4}  {desc}")
    separador()
    sel = input("  Seleccione operación: ").strip()
    mapa = {str(i + 1): op[1] for i, op in enumerate(operaciones)}
    if sel not in mapa:
        print("  Opción inválida.")
        input("  Presione Enter...")
        return menu_operacion(n_bits)
    return mapa[sel]


def menu_formato():
    separador()
    print("  Formato del resultado:")
    print("  [1]  Binario")
    print("  [2]  Decimal")
    print("  [3]  Ambos")
    separador()
    sel = input("  Seleccione formato: ").strip()
    if sel not in ('1', '2', '3'):
        print("  Opción inválida.")
        input("  Presione Enter...")
        return menu_formato()
    return sel


def mostrar_resultado(resultado, banderas, formato, n_bits, op_nombre, bits_a, bits_b):
    limpiar()
    separador('=')
    print(f"  Resultado — {op_nombre} ({n_bits} bits)")
    separador('=')
    print(f"  A        : {bits_a_str(bits_a)}")
    print(f"  B        : {bits_a_str(bits_b)}")
    separador()

    bin_str = bits_a_str(resultado)
    dec_sin = bits_a_decimal_sin_signo(resultado)
    dec_con = bits_a_decimal_con_signo(resultado)

    if formato in ('1', '3'):
        print(f"  Resultado (bin) : {bin_str}")
    if formato in ('2', '3'):
        print(f"  Resultado (dec sin signo) : {dec_sin}")
        print(f"  Resultado (dec con signo) : {dec_con}")

    separador()
    print("  Banderas:")
    print(f"    Z (Zero)     = {banderas['Z']}   {'← resultado es cero' if banderas['Z'] else ''}")
    print(f"    N (Negativo) = {banderas['N']}   {'← resultado negativo' if banderas['N'] else ''}")
    print(f"    C (Acarreo)  = {banderas['C']}   {'← hubo acarreo/borrow' if banderas['C'] else ''}")
    print(f"    V (Desborde) = {banderas['V']}   {'← desborde con signo' if banderas['V'] else ''}")
    separador('=')


def main():
    while True:
        n_bits = menu_bits()
        alu = ALU(n_bits)

        while True:
            limpiar()
            separador('=')
            print(f"   ALU  {n_bits} bits  — Menú principal")
            separador('=')
            print("  [1]  Nueva operación")
            print("  [2]  Cambiar tamaño de palabra")
            print("  [3]  Salir")
            separador()
            opc = input("  Seleccione: ").strip()

            if opc == '3':
                limpiar()
                print("  Saliendo del simulador.")
                return

            if opc == '2':
                break

            if opc != '1':
                continue

            bits_a = leer_operando('A', n_bits)
            op_nombre = menu_operacion(n_bits)

            # SHL y SHR solo usan A; B se pone en cero
            if op_nombre in ('SHL', 'SHR'):
                bits_b = [0] * n_bits
            else:
                bits_b = leer_operando('B', n_bits)

            opcode = ALU.OPERACIONES[op_nombre]
            resultado = alu.operar(bits_a, bits_b, opcode)
            banderas = alu.banderas()
            formato = menu_formato()
            mostrar_resultado(resultado, banderas, formato, n_bits, op_nombre, bits_a, bits_b)
            input("\n  Presione Enter para continuar...")


if __name__ == '__main__':
    main()
