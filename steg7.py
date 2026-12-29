import os
from PIL import Image
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Hash import keccak

def zero(n): return n&((n>>1)<<1)
def one(n): return n|1

def tobits(b): return "".join([bin(i).lstrip("0b").zfill(8) for i in b])
def tobytes(s): return b"".join([int(j,2).to_bytes(1,"big") for j in [s[i:i+8:] for i in range(0,len(s),8)]])

#class BitStringOverflow(Exception):
#    pass

def check(p):
    a = ["/" in p, "\\" in p, ".." in p]
    return (any(a) or not os.path.basename(p)==p)

class Steg:
    
    def update_metadata(self):       
        t = [bytes.fromhex(self.version),
            (self.data_length).to_bytes(4, "big"),
            bytes(32-len(self.filename))+(self.filename).encode("utf8"),
            (self.filename_length).to_bytes(1, "big"),
            self.misc]
        self.metadata = b"".join(t)
             
                                  
    def __init__(self, decoy_path, hidden_file=None, data=b""):

        if not (decoy_path and decoy_path):
            raise FileNotFoundError("Some file/s not found")
        
        self.decoy_path = os.path.abspath(decoy_path)
        self.hidden_file = os.path.abspath(hidden_file) if (hidden_file != None) else hidden_file
        
        self.version = "000700"       # 24 bits  / 3  bytes (this value is the data size-in-bits)
        self.data = data
        self.data_length = 0          # 32 bits  / 4  bytes
        self.filename = ""            # 256 bits / 32 chars
        self.filename_length = 0      # 8 bits   / 1  byte  (this value is the filename size-in-bytes)
        self.misc = b""               # 256 bits / 32 chars
        self.update_metadata()

        self.img = Image.open(decoy_path)

    def set_data(self, data):
        self.data = data
        
    def set_data_length(self, dlen):
        self.data_length = dlen
    
    def set_filename(self, name):
        self.filename = name
        
    def set_filename_length(self, fnlen):
        self.filename_length = fnlen

    def set_misc(self, misc):
        self.misc = misc
        
    def make(self, output_name, data=b"", password=""):

        if self.hidden_file is None and not self.data:
            raise ValueError("no data selected to hide. Add data first or use 'recover' method instead")
        self.img = self.img.convert("RGB")
        X, Y = self.img.size

        if self.hidden_file != None:
            self.set_filename(os.path.basename(self.hidden_file))
            self.set_filename_length(len(os.path.basename(self.hidden_file)))
            with open(self.hidden_file, "rb") as f:
                self.set_data(f.read())
            self.set_data_length(8*os.path.getsize(self.hidden_file))

        else:
            self.data = data if data else self.data
            self.set_filename(f"CustomData_{get_random_bytes(4).hex()}.txt")
            self.set_filename_length(len(self.filename))
            self.set_data_length(8*len(self.data))

        self.set_misc(bytes(32))
        self.update_metadata()
        

        payload = self.metadata + self.data

        if password:
            print("Encrypting...")
            key = keccak.new(data=password.encode("utf8"), digest_bits=256).digest()
            nonce = get_random_bytes(12)
            cipher = AES.new(key=key, mode=AES.MODE_GCM, nonce=nonce)
            payload, tag = cipher.encrypt_and_digest(payload)
            payload = nonce + tag + payload
            payload_length = (len(payload)).to_bytes(3, "big")
            payload = payload_length + payload            
            print("Successful encryption!")

        payload = tobits(payload)

        if len(payload) > X*Y*3:
            raise ValueError("data overflow: there are more bits than available LSBs")

        px = self.img.load()                
        subpx = []
        
        for y in range(Y):
            for x in range(X):
                subpx.append(px[x, y][0])
                subpx.append(px[x, y][1])
                subpx.append(px[x, y][2])

        for i in range(len(payload)):
            if payload[i] == "1":
                subpx[i] = one(subpx[i])
            elif payload[i] == "0":
                subpx[i] = zero(subpx[i])
                
        i = 0
        for y in range(Y):
            for x in range(X):
                px[x, y] = (subpx[i], subpx[i+1], subpx[i+2])
                i += 3

        self.img.save(output_name, format="PNG")

    def recover(self, output_path=None, password=""):
        output_path = os.path.dirname(self.decoy_path) if (output_path is None) else output_path
        self.img = self.img.convert("RGB")
        px = self.img.load()
        X, Y = self.img.size
        payload = [] # metadata is 576 bits

        for y in range(Y):
            for x in range(X):
                payload.append(str(px[x,y][0]%2))
                payload.append(str(px[x,y][1]%2))
                payload.append(str(px[x,y][2]%2))

        payload = "".join(payload)+"0"*(-len(payload)%8)

        if password:
            try:
                payload = tobytes(payload)
                key = keccak.new(data=password.encode("utf8"), digest_bits=256).digest()
                payload_length = int.from_bytes(payload[0:3], "big")
                nonce = payload[3:15]
                tag = payload[15:31]
                payload = payload[31:payload_length+3]
                cipher = AES.new(key=key, mode=AES.MODE_GCM, nonce=nonce)
                payload = cipher.decrypt_and_verify(payload, tag)
                payload = tobits(payload)
            except ValueError:
                print("Error en el proceso de descifrado")

        

        version = int(payload[0:24], 2)
        data_length = int(payload[24:56], 2)
        filename = tobytes(payload[56:312]).decode("utf8", errors="ignore")
        filename_length = int(payload[312:320], 2)
        filename = filename[32-filename_length:32]

        if check(filename):
            raise ValueError("u wanna 1337 me?")

        misc = tobytes(payload[320:576])
        data = tobytes(payload[576:576+data_length])

        with open(output_path + "/" + filename, "wb") as f:
            f.write(data)
