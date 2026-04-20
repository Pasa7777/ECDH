import secrets
# from sympy.ntheory.residue_ntheory import sqrt_mod
import zmq
import hashlib

a_equaliation = 486662
P = 2**255 - 19
N = 2**252 + 27742317777372353535851937790883648493
G_x = 9
G_y = 14781619447589544791020593568409986887264606134616475288964881837755586237401
d = secrets.randbelow(N) + 1

# y**2 = x**3 + 486662*x**2 + x (mod p)
# def get_y(x):
#     p = 2**255 - 19
#     # Вычисляем правую часть
#     rhs = (x**3 + 486662 * x**2 + x) % p
#     # Находим квадратные корни из rhs по модулю p
#     try:
#         roots = sqrt_mod(rhs, p, all_roots=True)
#         return [int(root) for root in roots] if roots else []
#     except:
#         return []

def multiply(x1, y1):
    x3, y3 = 0, 0
    if y1 == 0:  return [None, None]
    a = a_equaliation
    angle_coff = ((3*x1**2 + 2*a*x1 + 1) * pow((2*y1), -1 , P)) % P
    x3 = (angle_coff**2 - a - 2*x1) % P
    y3 = (angle_coff*(x1 - x3) - y1) % P
    return [x3, y3]

def addition(x1, y1, x2, y2):
      if x1 is None or y1 is None:  return [x2, y2]
      if x2 is None or y2 is None:  return [x1, y1]
      
      if x1 == x2 and y1 == y2:  return multiply(x1, y1)
      if (y1 + y2) % P == 0:  return [None, None]
      a = a_equaliation
      angle_coff = ((y2 - y1) * pow(x2 - x1, -1, P)) % P
      x3 = (angle_coff**2 - a - x1 - x2) % P
      y3 = (angle_coff*(x1 - x3) - y1) % P
      return [x3, y3]


def scalar_mult(k, x, y):
    result = [None, None]
    add = [x, y]         
    while k > 0:
        if k & 1:   result = addition(result[0], result[1], add[0], add[1])
        add = multiply(add[0], add[1])
        k >>= 1
    
    return result

Q_Bob = scalar_mult(d, G_x, G_y)

print("Запуск клиента Bob")
context = zmq.Context()
socket = context.socket(zmq.PAIR)
socket.connect("tcp://127.0.0.1:5555")


Q_Alice = socket.recv_pyobj()

socket.send_pyobj(Q_Bob)

S = scalar_mult(d, Q_Alice[0], Q_Alice[1])
S = str(S)
hash_S = hashlib.sha512()
hash_S.update(S.encode())
print(hash_S.hexdigest())