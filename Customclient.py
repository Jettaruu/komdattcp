#!/usr/bin/env python3
"""
tcp_client_gui.py
Client TCP dengan GUI pra-koneksi untuk IP dan Port Server, 
serta log handshake, port sumber, dan komunikasi teks.
"""
import socket
import threading
import datetime
import tkinter as tk
from tkinter import simpledialog, messagebox

# --- Konfigurasi Awal ---
SERVER_HOST = "127.0.0.1"
SERVER_PORT = 65432
client_socket = None # Socket global

# --- Fungsi Logging ---
def log(msg):
    """Mencatat pesan dengan timestamp."""
    waktu = datetime.datetime.now().strftime("%y-%m-%d %H:%M:%S")
    # Mencetak ke konsol
    print(f"[{waktu}] {msg}")
    # Jika GUI sudah siap, masukkan log ke area teks GUI
    if 'log_area' in globals():
        log_area.insert(tk.END, f"[{waktu}] {msg}\n")
        log_area.see(tk.END) # Scroll ke bawah

# --- Logika Jaringan ---
def receive_messages(sock, root):
    """Thread untuk menerima data dari server dan menampilkannya di GUI."""
    while True:
        try:
            data = sock.recv(1024)
            if not data:
                log("[!] Koneksi dengan server terputus.")
                break
            
            # Tampilkan pesan di GUI (dengan asumsi format chat)
            msg_received = data.decode().strip()
            log_area.insert(tk.END, msg_received + "\n")
            log_area.see(tk.END)
            
        except OSError:
            # Terjadi saat socket ditutup paksa
            log("[!] Socket telah ditutup.")
            break
        except Exception as e:
            log(f"[!] Error dalam menerima data: {e}")
            break

def send_message(event=None):
    """Mengambil pesan dari entry field dan mengirimkannya ke server."""
    global client_socket
    if client_socket is None:
        messagebox.showerror("Error", "Belum terhubung ke server.")
        return

    msg = input_field.get()
    if not msg:
        return

    input_field.delete(0, tk.END) # Hapus teks dari input field

    log(f"[->] Pengirim: {msg.strip()}")

    try:
        client_socket.sendall((msg + "\n").encode())
        if msg.lower() == "/quit":
            log("[i] Menutup koneksi...")
            client_socket.close()
            client_socket = None
            messagebox.showinfo("Koneksi", "Koneksi ditutup.")
            root.quit() # Menutup GUI
            
    except Exception as e:
        log(f"[!] Gagal mengirim pesan: {e}")
        messagebox.showerror("Error", "Gagal mengirim pesan.")
        
def connect_to_server(host, port, root):
    """Membuat koneksi TCP ke server."""
    global client_socket
    
    if client_socket is not None:
        messagebox.showinfo("Status", "Sudah terhubung.")
        return

    try:
        # Inisialisasi socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        log(f"[TCP] Membuka socket lokal...")

        # Koneksi
        sock.connect((host, port))
        client_socket = sock # Simpan socket yang berhasil

        local_addr, local_port = client_socket.getsockname()
        log(f"[TCP] Terhubung ke server {host}:{port} dari port lokal {local_port}")
        
        # Nonaktifkan tombol Connect dan aktifkan input
        connect_button.config(state=tk.DISABLED)
        input_field.config(state=tk.NORMAL)
        send_button.config(state=tk.NORMAL)

        # Jalankan thread penerima pesan
        threading.Thread(target=receive_messages, args=(client_socket, root), daemon=True).start()
        
    except socket.error as e:
        log(f"[!] Gagal terhubung: {e}")
        messagebox.showerror("Koneksi Gagal", f"Tidak dapat terhubung ke server {host}:{port}\nError: {e}")
        client_socket = None

# --- Fungsi GUI ---
def create_gui():
    """Membuat dan menjalankan jendela GUI utama."""
    global root, log_area, input_field, connect_button, send_button, ip_entry, port_entry
    
    root = tk.Tk()
    root.title("Client TCP dengan Log")
    
    # --- Frame Konfigurasi Koneksi ---
    config_frame = tk.Frame(root, padx=10, pady=10)
    config_frame.pack(side=tk.TOP, fill=tk.X)
    
    # Label dan Entry IP Server
    tk.Label(config_frame, text="IP Server:").pack(side=tk.LEFT)
    ip_entry = tk.Entry(config_frame, width=15)
    ip_entry.insert(0, SERVER_HOST)
    ip_entry.pack(side=tk.LEFT, padx=5)
    
    # Label dan Entry Port Server
    tk.Label(config_frame, text="Port Server:").pack(side=tk.LEFT)
    port_entry = tk.Entry(config_frame, width=8)
    port_entry.insert(0, str(SERVER_PORT))
    port_entry.pack(side=tk.LEFT, padx=5)
    
    # Tombol Connect
    connect_button = tk.Button(config_frame, text="Connect", 
        command=lambda: connect_to_server(ip_entry.get(), int(port_entry.get()), root))
    connect_button.pack(side=tk.LEFT, padx=10)
    
    # --- Area Log/Pesan ---
    log_label = tk.Label(root, text="Log Komunikasi:")
    log_label.pack(padx=10, pady=5, anchor=tk.W)
    
    log_area = tk.Text(root, wrap=tk.WORD, height=15, width=60)
    log_area.pack(padx=10, pady=5, fill=tk.BOTH, expand=True)
    
    # --- Frame Input Pesan ---
    input_frame = tk.Frame(root, padx=10, pady=10)
    input_frame.pack(side=tk.BOTTOM, fill=tk.X)
    
    # Input Field
    input_field = tk.Entry(input_frame, width=50, state=tk.DISABLED)
    input_field.bind("<Return>", send_message) # Bind tombol Enter
    input_field.pack(side=tk.LEFT, fill=tk.X, expand=True)
    
    # Tombol Send
    send_button = tk.Button(input_frame, text="Kirim", command=send_message, state=tk.DISABLED)
    send_button.pack(side=tk.LEFT, padx=5)
    
    # Tambahkan handler saat jendela ditutup
    def on_closing():
        global client_socket
        if client_socket:
            log("[i] Menutup koneksi saat menutup jendela...")
            try:
                # Kirim perintah /quit atau tutup socket
                client_socket.sendall("/quit\n".encode()) 
            except:
                pass # Socket mungkin sudah ditutup
            client_socket.close()
        root.destroy()
        
    root.protocol("WM_DELETE_WINDOW", on_closing)
    
    root.mainloop()

# --- Main Program ---
if __name__ == "__main__":
    create_gui()