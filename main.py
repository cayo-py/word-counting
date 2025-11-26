import time
import re
import os
from collections import Counter
from multiprocessing import Process, Manager, cpu_count

def clean_and_tokenize(text):
    text = text.lower()
    text = re.sub(r'[^a-z\s]', '', text)
    return text.split()

def read_file(filename):
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            content = file.read()
        return content
    except FileNotFoundError:
        print(f"Error: File {filename} tidak ditemukan.")
        return ""

def display_top_words(word_counts, title="Top 20 Kata"):
    print(f"\n{title}")
    print(f"{'No.':<5}{'Kata':<10}{'Jumlah Kemunculan':<20}")
    print("-" * 35)
    
    for idx, (word, count) in enumerate(word_counts.most_common(20), 1):
        print(f"{idx:<5}{word:<10}{count:<20}")

# PENDEKATAN SERIAL
def serial_word_count(words):
    word_counter = Counter(words)
    return word_counter

# PENDEKATAN PARALEL (MULTIPROSESING)
def worker_count_words(words, start_idx, end_idx, hasil_dict, process_id):
    bagian_kata = words[start_idx:end_idx]
    penghitung_lokal = Counter(bagian_kata)
    hasil_dict[process_id] = dict(penghitung_lokal)

def parallel_word_count(words, number_of_processes=4):
    total_words = len(words)
    chunk_size = total_words // number_of_processes
    
    manager = Manager()
    hasil_dict = manager.dict()
    
    processes = []
    
    for i in range(number_of_processes):
        start_idx = i * chunk_size
        if i == number_of_processes - 1:
            end_idx = total_words
        else:
            end_idx = (i + 1) * chunk_size
        
        p = Process(target=worker_count_words, args=(words, start_idx, end_idx, hasil_dict, i))
        processes.append(p)
        p.start()
    
    for p in processes:
        p.join()
    
    penghitung_gabungan = Counter()
    for process_hasil in hasil_dict.values():
        penghitung_gabungan.update(process_hasil)
    
    return penghitung_gabungan

# MAIN PROGRAM
def main():
    filename = "data.txt"

    # ==========================================
    print("> MEMUAT DATA <")
    print("="*20)
    print(f"Membaca file: {filename}")
    content = read_file(filename)
    
    print("Membersihkan dan tokenizing teks...")
    words = clean_and_tokenize(content)
    total_words = len(words)
    
    print(f"Total kata ditemukan: {total_words}")
    
    # ==========================================
    print("\n> PROGRAM SERIAL <")
    print("="*20)
    
    start_time_serial = time.time()
    serial_result = serial_word_count(words)
    end_time_serial = time.time()
    duration_serial = end_time_serial - start_time_serial
    
    print(f"Waktu Eksekusi Serial: {duration_serial:.5f} detik")
    display_top_words(serial_result, "[Hasil Serial - 20 Kata Sering Muncul]")

    # ==========================================
    print("\n> PROGRAM PARALEL <")
    print("="*20)
    
    number_of_processes = cpu_count()
    print(f"Jumlah Proses Worker: {number_of_processes}")
    
    start_time_parallel = time.time()
    parallel_result = parallel_word_count(words, number_of_processes)
    end_time_parallel = time.time()
    duration_parallel = end_time_parallel - start_time_parallel
    
    print(f"Waktu Eksekusi Paralel: {duration_parallel:.5f} detik")
    display_top_words(parallel_result, "[Hasil Paralel - 20 Kata Sering Muncul]")

    # ==========================================
    print("\n> RANGKUMAN <")
    print("="*20)
    
    if duration_parallel > 0:
        speedup = duration_serial / duration_parallel
    else:
        speedup = 0
    
    print(f"Perbandingan Waktu:")
    print(f"- Serial : {duration_serial:.3f} detik")
    print(f"- Paralel: {duration_parallel:.3f} detik")
    print(f"--> Speedup: {speedup:.2f}x")

if __name__ == '__main__':
    main()
