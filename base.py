import pandas as pd
import sys


# General implementation
def calculate_state(init_reg, seq):
    operations = seq[2:-2].split("],[")
    reg = init_reg.copy()
    for op in operations:
        idx = [int(s) for s in op[6:].split(",")]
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
    return reg


def one_op(old_reg, op):
    # op structure is '[""_"",n,m,l]'
    reg = old_reg.copy()
    idx = [int(s) for s in op[7:-1].split(",")]
    match op[3]:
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
            print("eliminamos", i, "de", power_library[i])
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


def create_pow(reg, seq, power_library, pow_to_allocate, priority_q, base):
    # print(f"buscando {pow_to_allocate}")
    idx = priority_q[0]
    if base == 2:
        if (pow_to_allocate-1) in power_library:
            # print("adding", pow_to_allocate-1, "twice")
            registro = power_library[pow_to_allocate-1]
            update_pow_library(power_library, priority_q, pow_to_allocate)
            return f"[\"\"+\"\",{registro},{registro},{idx}]"
    for i in range(1, 1+pow_to_allocate//2):
        pow = pow_to_allocate - i
        # print(f"try {pow} {i}")
        if pow in power_library and i in power_library:
            # print("multiplying ", pow, i)
            # Refrescamos las potencias que usamos
            priority_q.remove(power_library[pow])
            priority_q.append(power_library[pow])
            priority_q.remove(power_library[i])
            priority_q.append(power_library[i])
            update_pow_library(power_library, priority_q, pow_to_allocate)
            return f"[\"\"*\"\",{power_library[pow]},{power_library[i]},{idx}]"

    print("no lo tenemos")
    # Empieza la recursividad


def binary_solver(reg, objetivos, limit):
    init_reg = reg.copy()
    reg_n = len(reg)
    bin_objetivos = [bin(obj)[2:] for obj in objetivos]
    seq = "[[\"\"/\"\",0,0,0],[\"\"+\"\",0,0,1]"
    reg[0] = 1
    reg[1] = 2
    power_library = {}  # power_library[n] = m => 2^n in register m
    # we keep 1 and 2 in fixed registers because they are useful
    power_library[0] = 0
    power_library[1] = 1
    priority_q = [i for i in range(2, reg_n - 1)]

    # Take objective and see what we need to compute
    for obj_n, obj in enumerate(bin_objetivos):
        print(objetivos[obj_n], "->", obj)
        if obj_n != 0:
            restart_op = f"[\"\"-\"\",{reg_n - 1},{reg_n - 1},{reg_n - 1}]"
            seq = seq + "," + restart_op
            reg = one_op(reg, restart_op)

        pow_to_allocate = []  # a power we have to create
        idx_allocated = 0  # an index we are already using for a power we need
        for pow, i in enumerate(obj[::-1]):
            if i != "0":
                if pow not in power_library.keys():
                    # we have to put the power in a register
                    pow_to_allocate.append(pow)
                else:
                    idx_allocated = power_library[pow]
                    # if not a hardcoded power we refresh it
                    if idx_allocated in priority_q:
                        priority_q.remove(idx_allocated)
                        priority_q.append(idx_allocated)
                    adding_op = f"[\"\"+\"\",{idx_allocated},{reg_n - 1},{reg_n - 1}]"
                    seq = seq + "," + adding_op
                    reg = one_op(reg, adding_op)
        # print("En uso: ", idx_allocated)
        # print("hay que encontrar 2^: ", pow_to_allocate)
        for i in range(len(pow_to_allocate)):
            op = create_pow(reg, seq, power_library,
                            pow_to_allocate[i], priority_q, 2)

            adding_op = f"[\"\"+\"\",{power_library[pow_to_allocate[i]]
                                      },{reg_n - 1},{reg_n - 1}]"
            seq = seq + "," + op + "," + adding_op
            reg = one_op(reg, op)
            reg = one_op(reg, adding_op)

            # print("sequence: ", seq)
            # print("registers: ", reg)
            # print("queue: ", priority_q)
            # print("power_library: ", power_library)

    final_registers = calculate_state(init_reg, seq + "]")
    for i in range(reg_n):
        if reg[i] != final_registers[i]:
            raise Exception("Incoherence in registers")
    return seq+"]"


def eval_seq(seq):
    return seq.count(']') - 1


data = pd.read_csv(sys.argv[1])

for ex in range(data.shape[0]):
    n_registers = data["registers"][ex]
    # n_registers = 20
    start = str_to_list(data["starting_values"][ex])
    init_reg = start + [0 for _ in range(n_registers-len(start))]
    objetivos = str_to_list(data["targets"][ex])
    limit = data["value_limit"][ex]
    print(init_reg)
    seq = binary_solver(init_reg, objetivos, limit)

    # print(seq)
    print("operations:", eval_seq(seq))
# seq = "[[\"\"/\"\",0,0,1],[\"\"-\"\",0,1,2],[\"\"+\"\",0,2,3]]"
# reg = calculate_state(init_reg, seq)
