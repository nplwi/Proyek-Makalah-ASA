import time
import random
import copy
import math

# ==========================================
# 1. PERSIAPAN DATA (Konteks Informatika UNDIP)
# ==========================================

# Data Laboratorium (ID Lab, Kapasitas)
LABS = [
    {"id": "Lab_A", "capacity": 40},
    {"id": "Lab_B", "capacity": 30},
    {"id": "Lab_C", "capacity": 20}
]

# Data MatKul / Prak (ID, Jml Mhs)
# Anggap tiap prak memakai 1 slot waktu
COURSES = [
    {"id": "PBO", "students": 35},
    {"id": "Strukdat", "students": 38},
    {"id": "MBD", "students": 25},
    {"id": "Jarkom", "students": 28},
    {"id": "GTI", "students": 15},
    {"id": "ASA", "students": 18},
    {"id": "RPL", "students": 35},
    {"id": "AI", "students": 20}
]

NUM_SLOTS = 5 # Jml slot waktu yang tersedia dlm sehari

# ==========================================
# 2. FUNGSI OBJEKTIF (Menghitung Penalti)
# ==========================================
def calculate_penalty(schedule):
    penalty = 0
    
    # Cek Kapasitas
    for course_id, (lab_id, time_slot) in schedule.items():
        course = next(c for c in COURSES if c["id"] == course_id)
        lab = next(l for l in LABS if l["id"] == lab_id)
        
        if course["students"] > lab["capacity"]:
            penalty += 100 # Penalti karena kapasitas tidak muat
            
    # Cek Bentrok (Ruang dan Waktu yang sama)
    assigned_slots = {}
    for course_id, (lab_id, time_slot) in schedule.items():
        key = f"{lab_id}_{time_slot}"
        if key in assigned_slots:
            penalty += 1000 # Penalti berat untuk konflik jadwal
        assigned_slots[key] = course_id
        
    return penalty

# ==========================================
# 3. ALGORITMA GREEDY
# ==========================================
def greedy_scheduling():
    schedule = {}
    # Prioritaskan kelas dengan mahasiswa terbanyak (Heuristik)
    sorted_courses = sorted(COURSES, key=lambda x: x["students"], reverse=True)
    
    assigned_slots = set()
    
    for course in sorted_courses:
        assigned = False
        for slot in range(1, NUM_SLOTS + 1):
            # Cari lab yang kapasitasnya muat
            suitable_labs = sorted(LABS, key=lambda x: x["capacity"]) 
            for lab in suitable_labs:
                if course["students"] <= lab["capacity"]:
                    key = f"{lab['id']}_{slot}"
                    if key not in assigned_slots:
                        schedule[course["id"]] = (lab["id"], slot)
                        assigned_slots.add(key)
                        assigned = True
                        break
            if assigned:
                break
        
        # Jika tidak ada slot ideal, paksa masuk sembarang (akan kena penalti)
        if not assigned:
            schedule[course["id"]] = (LABS[0]["id"], 1) 
            
    return schedule

# ==========================================
# 4. ALGORITMA BRANCH AND BOUND (Rekursif)
# ==========================================
best_bb_schedule = None
best_bb_penalty = float('inf')

def branch_and_bound(course_index, current_schedule):
    global best_bb_schedule, best_bb_penalty
    
    # Bounding: kalo penalti saat ini sudah lebih buruk dari yang terbaik, potong (prune)
    if calculate_penalty(current_schedule) >= best_bb_penalty and best_bb_penalty != float('inf'):
        return
        
    # Jika semua kursus sudah dijadwalkan
    if course_index == len(COURSES):
        current_penalty = calculate_penalty(current_schedule)
        if current_penalty < best_bb_penalty:
            best_bb_penalty = current_penalty
            best_bb_schedule = copy.deepcopy(current_schedule)
        return
        
    course = COURSES[course_index]
    
    # Branching: coba tiap kombinasi Lab dan Slot Waktu
    for lab in LABS:
        for slot in range(1, NUM_SLOTS + 1):
            current_schedule[course["id"]] = (lab["id"], slot)
            branch_and_bound(course_index + 1, current_schedule)
            del current_schedule[course["id"]] # Backtrack

# ==========================================
# 5. ALGORITMA SIMULATED ANNEALING
# ==========================================
def simulated_annealing():
    # Buat jadwal acak awal
    current_schedule = {}
    for course in COURSES:
        lab = random.choice(LABS)
        slot = random.randint(1, NUM_SLOTS)
        current_schedule[course["id"]] = (lab["id"], slot)
        
    current_penalty = calculate_penalty(current_schedule)
    best_sa_schedule = copy.deepcopy(current_schedule)
    best_sa_penalty = current_penalty
    
    # Parameter SA
    T = 1000.0
    cooling_rate = 0.95
    
    while T > 0.1:
        # Tweak jadwal: Pilih satu matkul acak, pindahkan ke lab/slot acak
        new_schedule = copy.deepcopy(current_schedule)
        course_to_move = random.choice(COURSES)["id"]
        new_schedule[course_to_move] = (random.choice(LABS)["id"], random.randint(1, NUM_SLOTS))
        
        new_penalty = calculate_penalty(new_schedule)
        
        # Hitung probabilitas penerimaan
        if new_penalty < current_penalty:
            current_schedule = new_schedule
            current_penalty = new_penalty
            if new_penalty < best_sa_penalty:
                best_sa_penalty = new_penalty
                best_sa_schedule = copy.deepcopy(new_schedule)
        else:
            delta = new_penalty - current_penalty
            probability = math.exp(-delta / T)
            if random.random() < probability:
                current_schedule = new_schedule
                current_penalty = new_penalty
                
        T *= cooling_rate
        
    return best_sa_schedule

# ==========================================
# 6. RUNNER & PENGUKURAN WAKTU
# ==========================================
if __name__ == "__main__":
    print("=== Eksperimen Optimasi Penjadwalan Lab ===\n")
    
    # 1. Eksekusi Greedy
    start_time = time.time()
    greedy_res = greedy_scheduling()
    greedy_time = (time.time() - start_time) * 1000
    print(f"[Greedy] Penalti: {calculate_penalty(greedy_res)} | Waktu: {greedy_time:.2f} ms")
    
    # 2. Eksekusi Branch and Bound
    start_time = time.time()
    branch_and_bound(0, {})
    bb_time = (time.time() - start_time) * 1000
    print(f"[Branch & Bound] Penalti: {best_bb_penalty} | Waktu: {bb_time:.2f} ms")
    
    # 3. Eksekusi Simulated Annealing
    start_time = time.time()
    sa_res = simulated_annealing()
    sa_time = (time.time() - start_time) * 1000
    print(f"[Simulated Annealing] Penalti: {calculate_penalty(sa_res)} | Waktu: {sa_time:.2f} ms")