import pandas as pd
import sys
import csv


# General implementation
def calculate_state(init_reg, seq):
    operations = seq[2:-2].split("],[")
    reg = init_reg.copy()
    for op in operations:
        idx = [int(s) for s in op[4:].split(",")]
        match op[1]:
            case '+':
                reg[idx[2]] = int(reg[idx[0]] + reg[idx[1]])
            case '-':
                reg[idx[2]] = int(reg[idx[0]] - reg[idx[1]])
            case '*':
                reg[idx[2]] = int(reg[idx[0]] * reg[idx[1]])
            case '/':
                val1 = reg[idx[0]]
                val2 = reg[idx[1]]
                if val1 % val2 != 0:
                    raise Exception("non exact div")
                reg[idx[2]] = int(val1/val2)
    return reg


def one_op(reg, op):
    # op structure is '[\"_\",n,m,l]'
    idx = [int(s) for s in op[5:-1].split(",")]
    match op[2]:
        case '+':
            reg[idx[2]] = int(reg[idx[0]] + reg[idx[1]])
        case '-':
            reg[idx[2]] = int(reg[idx[0]] - reg[idx[1]])
        case '*':
            reg[idx[2]] = int(reg[idx[0]] * reg[idx[1]])
        case '/':
            val1 = reg[idx[0]]
            val2 = reg[idx[1]]
            if val1 % val2 != 0:
                raise Exception("non exact div")
            reg[idx[2]] = int(val1/val2)
    if reg[idx[2]] < 0:
        raise Exception("Numero negativo")


def str_to_list(problema):
    str_list = problema[1:-1].split(", ")
    lista = [int(s) for s in str_list]
    return lista


def to_base_b(n, b):
    if n == 0:
        return '0'
    nums = []
    while n:
        n, r = divmod(n, b)
        nums.append(str(r))
    return ''.join(reversed(nums))


def balanced_ternary(n):
    pure_3 = to_base_b(n, 3)
    inv_3 = ''.join(reversed(pure_3))
    balanced_3 = ""
    llevada = 0
    for i in range(len(inv_3)):
        if llevada == 0:
            if inv_3[i] == '2':
                balanced_3 = 'T' + balanced_3
                llevada = 1
            else:
                balanced_3 = inv_3[i] + balanced_3
        else:
            match inv_3[i]:
                case '2':
                    balanced_3 = '0' + balanced_3
                case '1':
                    balanced_3 = 'T' + balanced_3
                case '0':
                    balanced_3 = '1' + balanced_3
                    llevada = 0
    if llevada == 1:
        balanced_3 = '1' + balanced_3
    return balanced_3


# Solver implementation
def update_pow_library(power_library, priority_q, pow_to_allocate):
    idx = priority_q.pop(0)
    priority_q.append(idx)
    # REMOVE OLD POWER FIRST
    for i in power_library:
        if power_library[i] == idx:
            # print("eliminamos", i, "de", power_library[i])
            del power_library[i]
            break
    power_library[pow_to_allocate] = idx


def first_n_non_present(lista, n):
    result = [i for i in range(1, n+1)]
    for i in lista:
        if i in result:
            result.remove(i)
            result.append(result[-1]+1)
    return result


def create_pow(reg, power_library, pow_to_allocate, priority_q, base):
    # print(f"buscando {pow_to_allocate}")
    if base == 2:
        if (pow_to_allocate-1) in power_library:
            # print(f"adding 2^{pow_to_allocate-1} twice")
            registro = power_library[pow_to_allocate-1]
            update_pow_library(power_library, priority_q, pow_to_allocate)
            idx = priority_q[-1]
            op = f"[\"+\",{registro},{registro},{idx}]"
            one_op(reg, op)
            return op
    for i in range(1+pow_to_allocate//2):
        potencia = pow_to_allocate - i
        # print(f"try {potencia} {i}")
        if potencia in power_library and i in power_library:
            # print(f"multiplying 2^{pow} and 2^{i}")
            # Refrescamos las potencias que usamos
            if power_library[potencia] in priority_q:
                priority_q.remove(power_library[potencia])
                priority_q.append(power_library[potencia])
            if power_library[i] in priority_q:
                priority_q.remove(power_library[i])
                priority_q.append(power_library[i])
            update_pow_library(power_library, priority_q, pow_to_allocate)
            idx = priority_q[-1]
            op = f"[\"*\",{power_library[potencia]},{power_library[i]},{idx}]"
            one_op(reg, op)
            return op

    # Empieza la recursividad
    # print(f"necesitamos {base}^{pow_to_allocate}")
    # print(power_library)
    op = ""
    half_power = pow_to_allocate//2
    # print(reg)
    if half_power not in power_library:
        op = create_pow(reg, power_library,
                        pow_to_allocate//2, priority_q, base) + ','
    # print(reg)
    half_power_idx = power_library[half_power]

    if pow_to_allocate % 2 == 0:
        # go to 2^(n//2) and square to 2^n
        update_pow_library(power_library, priority_q, pow_to_allocate)
        idx = power_library[pow_to_allocate]
        op1 = f"[\"*\",{half_power_idx},{half_power_idx},{idx}]"
        one_op(reg, op1)
        op = op + op1

    else:
        # go to 2^((n-1)//2) and square to 2^(n-1)
        update_pow_library(power_library, priority_q, pow_to_allocate-1)
        idx1 = power_library[pow_to_allocate - 1]
        op1 = f"[\"*\",{half_power_idx},{half_power_idx},{idx1}]"
        one_op(reg, op1)

        # double 2^(n-1)
        update_pow_library(power_library, priority_q, pow_to_allocate)
        idx2 = power_library[pow_to_allocate]
        if base == 2:
            op2 = f"[\"+\",{idx1},{idx1},{idx2}]"
        elif base == 3:
            op2 = f"[\"*\",{idx1},{power_library[1]},{idx2}]"

        one_op(reg, op2)

        op = op + op1 + ',' + op2
    return op


def binary_solver(reg, objetivos, limit):
    init_reg = reg.copy()
    reg_n = len(reg)
    bin_objetivos = [bin(obj)[2:] for obj in objetivos]
    seq = "[[\"/\",0,0,0]"
    reg[0] = 1
    power_library = {}  # power_library[n] = m => 2^n in register m
    # we keep 1 fixed register because it is useful
    power_library[0] = 0
    priority_q = [i for i in range(1, reg_n - 1)]

    # Take objective and see what we need to compute
    for obj_n, obj in enumerate(bin_objetivos):
        # print(objetivos[obj_n], "->", obj)
        if obj_n != 0:
            restart_op = f"[\"-\",{reg_n - 1},{reg_n - 1},{reg_n - 1}]"
            seq = seq + "," + restart_op
            one_op(reg, restart_op)

        pow_to_allocate = []  # a power we have to create
        idx_allocated = 0  # an index we are already using for a power we need
        for potencia, v in enumerate(obj[::-1]):
            if v != "0":  # if we use that power we look for it
                if potencia not in power_library.keys():
                    # we have to put the power in a register
                    pow_to_allocate.append(potencia)
                else:
                    idx_allocated = power_library[potencia]
                    # if not a hardcoded power we refresh it
                    if idx_allocated in priority_q:
                        priority_q.remove(idx_allocated)
                        priority_q.append(idx_allocated)
                    adding_op = f"[\"+\",{idx_allocated},{reg_n - 1},{reg_n - 1}]"
                    seq = seq + "," + adding_op
                    one_op(reg, adding_op)
        # print("En uso: ", idx_allocated)
        # print("hay que encontrar 2^: ", pow_to_allocate)
        for i in range(len(pow_to_allocate)):
            op = create_pow(reg, power_library,
                            pow_to_allocate[i], priority_q, 2)

            adding_op = f"[\"+\",{power_library[pow_to_allocate[i]]
                                  },{reg_n - 1},{reg_n - 1}]"
            seq = seq + "," + op + "," + adding_op
            one_op(reg, adding_op)

            # print("sequence: ", op, "and", adding_op)
            # print("registers: ", reg)
            # print("queue: ", priority_q)
            # print("power_library: ", power_library)

    final_registers = calculate_state(init_reg, seq + "]")
    # print(reg)
    # print(final_registers)

    for i in range(reg_n):
        if reg[i] != final_registers[i]:
            raise Exception("Incoherence in registers")
    return seq+"]"


def ternary_solver(reg, objetivos, limit):
    init_reg = reg.copy()
    reg_n = len(reg)
    tri_objetivos = [balanced_ternary(obj) for obj in objetivos]
    seq = "[[\"/\",0,0,0],[\"+\",0,0,1],[\"+\",1,0,1]"
    reg[0] = 1
    reg[1] = 3
    power_library = {}  # power_library[n] = m => 3^n in register m
    # now we keep 1 and 3 in fixed registers
    power_library[0] = 0
    power_library[1] = 1
    priority_q = [i for i in range(1, reg_n - 1)]
    # print(reg)
    # Take objective and see what we need to compute
    for obj_n, new_obj in enumerate(tri_objetivos):
        if obj_n != 0:
            restart_op = f"[\"-\",{reg_n - 1},{reg_n - 1},{reg_n - 1}]"
            seq = seq + "," + restart_op
            one_op(reg, restart_op)
            obj = new_obj
        else:
            obj = new_obj

        inv_obj = ''.join(reversed(obj))
        # print(objetivos[obj_n], "->", obj)

        pow_to_allocate = []  # a power we have to create
        idx_allocated = 0  # an index we are already using for a power we need
        inverted = False
        highest_pow = -1
        for potencia, v in enumerate(obj[::-1]):
            if v != "0":
                if potencia not in power_library.keys():
                    # we have to put the power in a register
                    pow_to_allocate.append(potencia)
                else:
                    # print(f"digit: {v}, power: {potencia}")
                    idx_allocated = power_library[potencia]
                    highest_pow = potencia
                    # if not a hardcoded power we refresh it
                    if idx_allocated in priority_q:
                        priority_q.remove(idx_allocated)
                        priority_q.append(idx_allocated)
                    if not inverted:
                        if v == "1":
                            adding_op = f"[\"+\",{idx_allocated},{
                                reg_n - 1},{reg_n - 1}]"
                            seq = seq + "," + adding_op
                            one_op(reg, adding_op)
                        else:
                            sub_op = f"[\"-\",{idx_allocated},{reg_n - 1},{reg_n - 1}]"
                            seq = seq + "," + sub_op
                            one_op(reg, sub_op)
                            inverted = True
                    else:
                        if v == "1":
                            adding_op = f"[\"-\",{idx_allocated},{
                                reg_n - 1},{reg_n - 1}]"
                            seq = seq + "," + adding_op
                            one_op(reg, adding_op)
                            inverted = False
                        else:
                            sub_op = f"[\"+\",{idx_allocated},{reg_n - 1},{reg_n - 1}]"
                            seq = seq + "," + sub_op
                            one_op(reg, sub_op)
                    # print("registers: ", reg)

        # print("En uso: ", idx_allocated)
        # print("\nhay que encontrar 3^: ", pow_to_allocate)
        if pow_to_allocate:
            if pow(3, pow_to_allocate[-1]) <= limit:
                # podemos alocar la potencia mas grande sin pasar del limite
                careful = 0
            else:
                # hay que ponerse creativo
                careful = 1

            for i in range(len(pow_to_allocate)-careful):
                op = create_pow(reg, power_library,
                                pow_to_allocate[i], priority_q, 3)
                seq = seq + "," + op
                # print(f"digit: {inv_obj[pow_to_allocate[i]]}")
                if (inverted and inv_obj[pow_to_allocate[i]] == 'T') | (not inverted and inv_obj[pow_to_allocate[i]] == '1'):
                    adding_op = f"[\"+\",{power_library[pow_to_allocate[i]]},{
                        reg_n - 1},{reg_n - 1}]"
                    seq = seq + "," + adding_op
                    one_op(reg, adding_op)
                    highest_pow = max(highest_pow, pow_to_allocate[i])
                else:
                    if pow_to_allocate[i] > highest_pow:
                        subs_op = f"[\"-\",{power_library[pow_to_allocate[i]]
                                            },{reg_n - 1},{reg_n - 1}]"
                        seq = seq + "," + subs_op
                        one_op(reg, subs_op)
                        highest_pow = pow_to_allocate[i]
                        inverted = not inverted
                    else:
                        subs_op = f"[\"-\",{reg_n - 1},{
                            power_library[pow_to_allocate[i]]},{reg_n - 1}]"
                        seq = seq + "," + subs_op
                        one_op(reg, subs_op)

                # print("registers: ", reg)
                # print("sequences: ", seq)
                # print("queue: ", priority_q)
                # print("power_library: ", power_library)
            # last power
            if careful:
                # print("cosas")
                # otl = pow(3, pow_to_allocate[-1])
                if (pow_to_allocate[-1] - 1) not in power_library:
                    op = create_pow(reg, power_library,
                                    pow_to_allocate[-1] - 1, priority_q, 3)
                    seq = seq + "," + op
                last_reg = power_library[pow_to_allocate[-1] - 1]
                last_op = seq[seq.rfind("["):]
                op_redundante = f"[\"-\",{last_reg},{reg_n - 1},{reg_n - 1}]"
                if last_op[3:] == op_redundante[3:] and False:
                    print("ahorrando")
                    seq = seq[:-len(last_op)-1]
                    # print(seq)
                    print("pre-rebobinar:", reg)
                    reg = calculate_state(init_reg, seq+']')
                    print("rebobinamos:", reg)

                    # volvemos al estado de antes porque podemos evitar dos
                    # operaciones pero no se como prever esto
                    pos = len(obj) - pow_to_allocate[-1]
                    print(pos)
                    if pos < len(obj):
                        while (obj[pos] == '0'):
                            if pos == len(obj) - 1:
                                break
                            pos += 1
                    print(pos)

                    if obj[pos] == 'T':
                        inverted = True
                    elif obj[pos] == '1':
                        inverted = False

                    if inverted:
                        print("inverted")
                        op1 = f"[\"-\",{last_reg},{reg_n - 1},{reg_n - 1}]"
                        op2 = f"[\"+\",{last_reg},{reg_n - 1},{reg_n - 1}]"
                        seq = seq + ',' + op1 + ',' + op2
                        one_op(reg, op1)
                        one_op(reg, op2)
                    else:
                        print("not inverted")
                        op1 = f"[\"+\",{last_reg},{reg_n - 1},{reg_n - 1}]"
                        seq = seq + ',' + op1 + ',' + op1
                        one_op(reg, op1)
                        one_op(reg, op1)

                else:
                    # print("dejate de optimizar")
                    if reg[-1] > reg[last_reg]:
                        op1 = f"[\"-\",{reg_n - 1},{last_reg},{reg_n - 1}]"
                        op2 = f"[\"-\",{last_reg},{reg_n - 1},{reg_n - 1}]"
                        op3 = f"[\"+\",{last_reg},{reg_n - 1},{reg_n - 1}]"
                        one_op(reg, op1)
                        one_op(reg, op2)
                        one_op(reg, op3)
                        seq = seq + ',' + op1 + ',' + op2 + ',' + op3
                    else:
                        op1 = f"[\"-\",{last_reg},{reg_n - 1},{reg_n - 1}]"
                        op2 = f"[\"+\",{last_reg},{reg_n - 1},{reg_n - 1}]"
                        one_op(reg, op1)
                        one_op(reg, op2)
                        one_op(reg, op2)
                        seq = seq + ',' + op1 + ',' + op2 + ',' + op2
        if reg[-1] != objetivos[obj_n]:
            print("ojo")
            # print(reg)
        # print(f"llegamos. reg[-1] = {reg[-1]}\n")

    final_registers = calculate_state(init_reg, seq + "]")
    for i in range(reg_n):
        if reg[i] != final_registers[i]:
            raise Exception("Incoherence in registers")
    return seq+"]"


def eval_seq(seq):
    return seq.count(']') - 1


data = pd.read_csv(sys.argv[1])
solution = [['id', 'program']]
total = 0
for ex in range(data.shape[0]):
    n_registers = data["registers"][ex]
    start = str_to_list(data["starting_values"][ex])
    objetivos = str_to_list(data["targets"][ex])
    limit = data["value_limit"][ex]

    # print("BINARY")
    init_reg = start + [0 for _ in range(n_registers-len(start))]
    seq2 = binary_solver(init_reg, objetivos, limit)
    len2 = eval_seq(seq2)
    # print(len2)

    # print("\nTERNARY")
    init_reg = start + [0 for _ in range(n_registers-len(start))]
    seq3 = ternary_solver(init_reg, objetivos, limit)
    len3 = eval_seq(seq3)

    # and save to csv
    if len2 > len3:
        total += len3
        new_line = [data["id"][ex], seq3]
        # print(seq3)
    else:
        total += len2
        new_line = [data["id"][ex], seq2]
        # print(seq2)
    solution.append(new_line)

with open('solution.csv', 'w', newline='') as csvfile:
    writer = csv.writer(csvfile, lineterminator="\n")
    writer.writerows(solution)
print("total operations:", total)
