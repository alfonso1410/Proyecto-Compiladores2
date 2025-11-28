class GeneradorMIPS:
    def __init__(self):
        self.variables = set()
        self.cadenas = {}
        self.contador_cadenas = 0

    def es_numero(self, s):
        try:
            float(s)
            return True
        except ValueError:
            return False

    def es_cadena(self, s):
        return s and s.startswith('"') and s.endswith('"')

    def recolectar_variables(self, lista_cuadruplos):

        for cuad in lista_cuadruplos:

            for arg in [cuad.arg1, cuad.arg2, cuad.res]:

                if arg and not self.es_numero(arg) and not self.es_cadena(arg):
                    if cuad.op in ['LABEL', 'GOTO', 'IF_FALSE'] and arg == cuad.res:
                        continue  # Es una etiqueta, ignorar

                    self.variables.add(arg)

            # RECOLECCIÓN DE CADENAS
            if self.es_cadena(cuad.arg1) and cuad.arg1 not in self.cadenas:
                self.contador_cadenas += 1
                etiqueta = f"str_{self.contador_cadenas}"
                self.cadenas[cuad.arg1] = etiqueta

    def generar(self, lista_cuadruplos, nombre_archivo="resultado.asm"):
        self.recolectar_variables(lista_cuadruplos)

        with open(nombre_archivo, 'w') as f:
            # SECCIÓN DE DATOS
            f.write(".data\n")

            # Declarar Variables Numéricas
            for var in self.variables:
                f.write(f"    {var}: .word 0\n")

            for contenido, etiqueta in self.cadenas.items():
                f.write(f"    {etiqueta}: .asciiz {contenido}\n")

            # SECCIÓN DE CÓDIGO
            f.write("\n.text\n")
            f.write("main:\n")

            for cuad in lista_cuadruplos:
                f.write(f"    # {cuad}\n")
                op = cuad.op

                # OPERACIONES ARITMÉTICAS
                if op in ['+', '-', '*', '/', '<', '>', '==']:
                    # Cargar Operando
                    if self.es_numero(cuad.arg1):
                        f.write(f"    li $t0, {cuad.arg1}\n")
                    else:
                        f.write(f"    lw $t0, {cuad.arg1}\n")

                    # Cargar Operando
                    if self.es_numero(cuad.arg2):
                        f.write(f"    li $t1, {cuad.arg2}\n")
                    else:
                        f.write(f"    lw $t1, {cuad.arg2}\n")

                    # Operar
                    if op == '+':
                        f.write("    add $t2, $t0, $t1\n")
                    elif op == '-':
                        f.write("    sub $t2, $t0, $t1\n")
                    elif op == '*':
                        f.write("    mul $t2, $t0, $t1\n")
                    elif op == '/':
                        f.write("    div $t0, $t1\n")
                        f.write("    mflo $t2\n")
                    elif op == '<':
                        f.write("    slt $t2, $t0, $t1\n")
                    elif op == '>':
                        f.write("    sgt $t2, $t0, $t1\n")
                    elif op == '==':
                        f.write("    seq $t2, $t0, $t1\n")

                    # Guardar resultado
                    f.write(f"    sw $t2, {cuad.res}\n")

                # ASIGNACIÓN
                elif op == '=':
                    if self.es_numero(cuad.arg1):
                        f.write(f"    li $t0, {cuad.arg1}\n")
                    else:
                        f.write(f"    lw $t0, {cuad.arg1}\n")
                    f.write(f"    sw $t0, {cuad.res}\n")

                elif op == 'PRINT':
                    # CASO A: Imprimir Texto
                    if self.es_cadena(cuad.arg1):
                        f.write("    li $v0, 4\n")
                        etiqueta = self.cadenas[cuad.arg1]
                        f.write(f"    la $a0, {etiqueta}\n")

                    # CASO B: Imprimir Número
                    else:
                        f.write("    li $v0, 1\n")
                        if self.es_numero(cuad.arg1):
                            f.write(f"    li $a0, {cuad.arg1}\n")
                        else:
                            f.write(f"    lw $a0, {cuad.arg1}\n")

                    f.write("    syscall\n")

                    f.write("    li $a0, 10\n")
                    f.write("    li $v0, 11\n")
                    f.write("    syscall\n")

                # SALTOS Y ETIQUETAS
                elif op == 'LABEL':
                    f.write(f"{cuad.res}:\n")

                elif op == 'GOTO':
                    f.write(f"    j {cuad.res}\n")

                elif op == 'IF_FALSE':
                    if self.es_numero(cuad.arg1):
                        f.write(f"    li $t0, {cuad.arg1}\n")
                    else:
                        f.write(f"    lw $t0, {cuad.arg1}\n")
                    f.write(f"    beqz $t0, {cuad.res}\n")

            f.write("\n    # Fin del programa\n")
            f.write("    li $v0, 10\n")
            f.write("    syscall\n")