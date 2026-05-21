# Sumador de 1 bit con compuertas lógicas
class SumadorCompleto:
    def operar(self, a, b, cin):
        suma = a ^ b ^ cin
        cout = (a & b) | (b & cin) | (a & cin)
        return suma, cout


# Encadena N sumadores completos para N bits (Ripple Carry)
class SumadorParalelo:
    def __init__(self, n_bits):
        self.n_bits = n_bits
        self.sumadores = [SumadorCompleto() for _ in range(n_bits)]

    def sumar(self, bits_a, bits_b, cin=0):
        resultado = []
        acarreo = cin

        for i in range(self.n_bits):
            suma, acarreo = self.sumadores[i].operar(bits_a[i], bits_b[i], acarreo)
            resultado.append(suma)

        return resultado, acarreo
