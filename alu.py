from componentes import SumadorParalelo
from utils import decimal_a_bits

class ALU:
    OPERACIONES = {
        'ADD': 0b000,
        'SUB': 0b001,
        'AND': 0b010,
        'OR':  0b011,
        'XOR': 0b100,
        'SHL': 0b101,
        'SHR': 0b110,
    }

    def __init__(self, n_bits):
        if n_bits not in (2, 4, 8, 16):
            raise ValueError("n_bits debe ser 2, 4, 8 o 16.")
        self.n_bits = n_bits
        self.sumador = SumadorParalelo(n_bits)

        # Registro de banderas
        self.flag_z = 0  # Zero
        self.flag_n = 0  # Negativo/Signo
        self.flag_c = 0  # Acarreo
        self.flag_v = 0  # Desborde con signo

    def _actualizar_banderas(self, resultado, cout, bits_a, bits_b, es_resta=False):
        msb = self.n_bits - 1

        self.flag_c = cout
        self.flag_n = resultado[msb]
        self.flag_z = 1 if all(b == 0 for b in resultado) else 0

        # Desborde: ocurre cuando los operandos tienen igual signo y el resultado tiene signo distinto
        signo_a = bits_a[msb]
        signo_b = bits_b[msb]
        signo_r = resultado[msb]

        if es_resta:
            # En resta A - B se complementa B, así que el signo efectivo de B se invierte
            signo_b = 1 - signo_b

        self.flag_v = 1 if (signo_a == signo_b) and (signo_r != signo_a) else 0

    def _complemento_a2(self, bits):
        # Invierte todos los bits y suma 1
        invertidos = [1 - b for b in bits]
        uno = decimal_a_bits(1, self.n_bits)
        resultado, _ = self.sumador.sumar(invertidos, uno)
        return resultado

    def operar(self, bits_a, bits_b, opcode):
        if len(bits_a) != self.n_bits or len(bits_b) != self.n_bits:
            raise ValueError("Los operandos no coinciden con el tamaño de la ALU.")

        resultado = [0] * self.n_bits
        cout = 0

        if opcode == self.OPERACIONES['ADD']:
            resultado, cout = self.sumador.sumar(bits_a, bits_b)
            self._actualizar_banderas(resultado, cout, bits_a, bits_b)

        elif opcode == self.OPERACIONES['SUB']:
            # Resta mediante complemento a 2: A + (~B + 1)
            bits_b_neg = self._complemento_a2(bits_b)
            resultado, cout = self.sumador.sumar(bits_a, bits_b_neg)
            # En resta con complemento a 2, acarreo de salida indica que NO hay borrow
            self._actualizar_banderas(resultado, cout, bits_a, bits_b, es_resta=True)

        elif opcode == self.OPERACIONES['AND']:
            resultado = [bits_a[i] & bits_b[i] for i in range(self.n_bits)]
            self.flag_c = 0
            self.flag_v = 0
            self.flag_n = resultado[self.n_bits - 1]
            self.flag_z = 1 if all(b == 0 for b in resultado) else 0

        elif opcode == self.OPERACIONES['OR']:
            resultado = [bits_a[i] | bits_b[i] for i in range(self.n_bits)]
            self.flag_c = 0
            self.flag_v = 0
            self.flag_n = resultado[self.n_bits - 1]
            self.flag_z = 1 if all(b == 0 for b in resultado) else 0

        elif opcode == self.OPERACIONES['XOR']:
            resultado = [bits_a[i] ^ bits_b[i] for i in range(self.n_bits)]
            self.flag_c = 0
            self.flag_v = 0
            self.flag_n = resultado[self.n_bits - 1]
            self.flag_z = 1 if all(b == 0 for b in resultado) else 0

        elif opcode == self.OPERACIONES['SHL']:
            # Desplazamiento izquierda: el bit de mayor peso sale como acarreo
            cout = bits_a[self.n_bits - 1]
            resultado = [0] + bits_a[:self.n_bits - 1]
            self.flag_c = cout
            self.flag_v = 0
            self.flag_n = resultado[self.n_bits - 1]
            self.flag_z = 1 if all(b == 0 for b in resultado) else 0

        elif opcode == self.OPERACIONES['SHR']:
            # Desplazamiento derecha lógico: entra 0 por el MSB
            cout = bits_a[0]
            resultado = bits_a[1:] + [0]
            self.flag_c = cout
            self.flag_v = 0
            self.flag_n = resultado[self.n_bits - 1]
            self.flag_z = 1 if all(b == 0 for b in resultado) else 0

        else:
            raise ValueError(f"Opcode desconocido: {opcode}")

        return resultado

    def banderas(self):
        return {
            'Z': self.flag_z,
            'N': self.flag_n,
            'C': self.flag_c,
            'V': self.flag_v,
        }
