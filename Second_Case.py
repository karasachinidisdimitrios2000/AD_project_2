import threading
import time
import random

K = 5  # Χωρητικότητα γέφυρας

#ΣΗΜΑΤΟΦΟΡΟΙ ΚΑΙ LOCKS
capacity = threading.Semaphore(K)       
bridge_lock = threading.Lock()          
turnstile = threading.Lock()            
print_lock = threading.Lock()           

mutexA = threading.Lock()
countA = 0 # Μετράει πόσοι θέλουν να περάσουν (Η Ομάδα)

mutexB = threading.Lock()
countB = 0

mutexDisplay = threading.Lock()
people_on_bridge = 0 # Μετράει πόσοι είναι στην γέφυρα

#ΒΟΗΘΗΤΙΚΗ ΣΥΝΑΡΤΗΣΗ ΕΚΤΥΠΩΣΗΣ
def safe_print(message):
    with print_lock:
        print(message)

#ΛΕΙΤΟΥΡΓΙΕΣ Α
def arrive_A(id):
    global countA, people_on_bridge
    
    # Lightswitch & Turnstile Logic
    turnstile.acquire()
    mutexA.acquire()
    countA += 1
    if countA == 1:
        bridge_lock.acquire() 
    mutexA.release()
    turnstile.release()

    #Capacity: Εδώ μπλοκάρουν όσοι περισσεύουν από το Κ
    capacity.acquire() 

    # CRITICAL SECTION
    # Ενημέρωση του μετρητή "πάνω στη γέφυρα" για το Print
    with mutexDisplay:
        people_on_bridge += 1
        current_load = people_on_bridge
    
    safe_print(f"🟢 [Α-{id}] ΜΠΗΚΕ. (Γέφυρα: {current_load}/{K} | Περιμένουν απ' έξω: {countA - current_load})")
    
    time.sleep(random.uniform(1.5, 3.0)) 

def depart_A(id):
    global countA, people_on_bridge
    
    # Ενημέρωση του μετρητή "πάνω στη γέφυρα"
    with mutexDisplay:
        people_on_bridge -= 1
        
    safe_print(f"⚪ [Α-{id}] ΒΓΗΚΕ.")
    capacity.release()

    mutexA.acquire()
    countA -= 1
    if countA == 0:
        bridge_lock.release()
        safe_print("   --- Η Γέφυρα είναι ελεύθερη για τους Β ---")
    mutexA.release()

#ΛΕΙΤΟΥΡΓΙΕΣ Β
def arrive_B(id):
    global countB, people_on_bridge
    
    turnstile.acquire()
    mutexB.acquire()
    countB += 1
    if countB == 1:
        bridge_lock.acquire()
    mutexB.release()
    turnstile.release()

    capacity.acquire()

    with mutexDisplay:
        people_on_bridge += 1
        current_load = people_on_bridge

    safe_print(f"🔴 [Β-{id}] ΜΠΗΚΕ. (Γέφυρα: {current_load}/{K} | Περιμένουν απ' έξω: {countB - current_load})")
    time.sleep(random.uniform(1.5, 3.0))

def depart_B(id):
    global countB, people_on_bridge
    
    with mutexDisplay:
        people_on_bridge -= 1

    safe_print(f"⚪ [Β-{id}] ΒΓΗΚΕ.")
    capacity.release()

    mutexB.acquire()
    countB -= 1
    if countB == 0:
        bridge_lock.release()
        safe_print("   --- Η Γέφυρα είναι ελεύθερη για τους Α ---")
    mutexB.release()

#WORKERS
def pedestrian_A_thread(id):
    time.sleep(random.uniform(0.1, 0.3)) 
    safe_print(f"   [Α-{id}] Έφτασε στην είσοδο.")
    arrive_A(id)
    depart_A(id)

def pedestrian_B_thread(id):
    time.sleep(random.uniform(0.1, 0.3))
    safe_print(f"   [Β-{id}] Έφτασε στην είσοδο.")
    arrive_B(id)
    depart_B(id)

#  MAIN 
if __name__ == "__main__":
    print(f"--- Έναρξη Προσομοίωσης Case 2 (Μαζική Άφιξη) με Κ={K} ---")
    threads = []
    
    # ΚΥΜΑ Α (10 άτομα)
    print("\n>>> Έρχεται μεγάλο κύμα από 10 Πράσινους (Α)...")
    for i in range(10):
        t = threading.Thread(target=pedestrian_A_thread, args=(i,))
        threads.append(t)
        t.start()
        time.sleep(0.1)

    time.sleep(6) # Χρόνος για να δεις τη γέφυρα να γεμίζει

    # ΚΥΜΑ Β (10 άτομα)
    print("\n>>> Έρχεται μεγάλο κύμα από 10 Κόκκινους (Β)...")
    for i in range(10, 20):
        t = threading.Thread(target=pedestrian_B_thread, args=(i,))
        threads.append(t)
        t.start()
        time.sleep(0.1)

    for t in threads:
        t.join()
    print("--- Τέλος Προσομοίωσης ---")