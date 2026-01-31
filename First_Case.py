import threading
import time
import random

K = 10  # Χωρητικότητα γέφυρας (Δοκίμασε 3, 5, 10)
TOTAL_PEDESTRIANS = 20 

# ΣΗΜΑΤΟΦΟΡΟΙ ΚΑΙ LOCKS
capacity = threading.Semaphore(K)       # Έλεγχος χωρητικότητας
bridge_lock = threading.Lock()          # Αποκλεισμός κατεύθυνσης (Μόνο Α ή Μόνο Β)
turnstile = threading.Lock()            # Δικαιοσύνη (Starvation freedom)
print_lock = threading.Lock()           # Για την κοσνόλα εμφάνισης

# Μεταβλητές για την Κατεύθυνση Α (Πράσινοι)
mutexA = threading.Lock()
countA = 0

# Μεταβλητές για την Κατεύθυνση Β (Κόκκινοι)
mutexB = threading.Lock()
countB = 0

# --- ΝΕΟ: ΜΕΤΡΗΤΗΣ ΓΙΑ ΤΟ PRINT (Οπτική Επιβεβαίωση) ---
mutexDisplay = threading.Lock()
people_on_bridge = 0 # Μετράει πόσοι είναι ΠΡΑΓΜΑΤΙΚΑ μέσα τώρα

#ΒΟΗΘΗΤΙΚΗ ΣΥΝΑΡΤΗΣΗ ΕΚΤΥΠΩΣΗΣ
def safe_print(message):
    """Τυπώνει με ασφάλεια ώστε να μην μπλέκονται οι γραμμές."""
    with print_lock:
        print(message)

# ΚΩΔΙΚΑΣ ΚΑΤΕΥΘΥΝΣΗΣ Α 
def arrive_A(id):
    global countA, people_on_bridge
    
    # 1. Turnstile: Ζητάμε σειρά. Αν υπάρχει Β που περιμένει, δεν μπαίνουμε.
    turnstile.acquire()
    
    # Lightswitch: Ο πρώτος κλειδώνει τη γέφυρα
    mutexA.acquire()
    countA += 1
    if countA == 1:
        bridge_lock.acquire() 
    mutexA.release()
    
    turnstile.release() # Απελευθερώνουμε το τουρνικέ

    # 2. Capacity: Αν η γέφυρα είναι γεμάτη, περιμένουμε
    capacity.acquire() 

    # CRITICAL SECTION (Πέρασμα)
    # Εδώ τυπώνουμε και το countA για να βλέπουμε πόσοι είναι μέσα
    with mutexDisplay:
        people_on_bridge += 1
        current_load = people_on_bridge

    safe_print(f"🟢 [Α-{id}] ΜΠΗΚΕ στη γέφυρα. (Γέφυρα: {current_load}/{K} | Ουρά Α: {countA - current_load})")
    
    # Αυξημένος χρόνος περάσματος για να προλάβει να γεμίσει η γέφυρα
    time.sleep(random.uniform(1.0, 3.0)) 

def depart_A(id):
    global countA, people_on_bridge
    
    with mutexDisplay:
        people_on_bridge -= 1

    safe_print(f"⚪ [Α-{id}] ΒΓΗΚΕ από τη γέφυρα.")
    capacity.release() # Ελευθερώνουμε θέση

    # Lightswitch: Ο τελευταίος ξεκλειδώνει τη γέφυρα
    mutexA.acquire()
    countA -= 1
    if countA == 0:
        bridge_lock.release()
        safe_print("   --- Η Γέφυρα είναι ελεύθερη για τους Β ---")
    mutexA.release()

# ΚΩΔΙΚΑΣ ΚΑΤΕΥΘΥΝΣΗΣ Β 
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

    #CRITICAL SECTION
    with mutexDisplay:
        people_on_bridge += 1
        current_load = people_on_bridge

    safe_print(f"🔴 [Β-{id}] ΜΠΗΚΕ στη γέφυρα. (Γέφυρα: {current_load}/{K} | Ουρά Β: {countB - current_load})")
    time.sleep(random.uniform(1.0, 3.0))

def depart_B(id):
    global countB, people_on_bridge 
    
    with mutexDisplay:
        people_on_bridge -= 1

    safe_print(f"⚪ [Β-{id}] ΒΓΗΚΕ από τη γέφυρα.")
    capacity.release()

    mutexB.acquire()
    countB -= 1
    if countB == 0:
        bridge_lock.release()
        safe_print("   --- Η Γέφυρα είναι ελεύθερη για τους Α ---")
    mutexB.release()

# ΝΗΜΑΤΑ (WORKERS)
def pedestrian_A_thread(id):
    # Πολύ γρήγορη άφιξη για να δημιουργηθεί συνωστισμός στην είσοδο
    time.sleep(random.uniform(0.1, 0.5)) 
    safe_print(f"   [Α-{id}] Έφτασε στην είσοδο.")
    arrive_A(id)
    depart_A(id)

def pedestrian_B_thread(id):
    time.sleep(random.uniform(0.1, 0.5))
    safe_print(f"   [Β-{id}] Έφτασε στην είσοδο.")
    arrive_B(id)
    depart_B(id)

"-----------------------------------------------"
# MAIN
if __name__ == "__main__":
    print(f"--- Έναρξη Προσομοίωσης με Κ={K} ---")
    
    threads = []
    
    # Δημιουργία τυχαίων πεζών
    for i in range(TOTAL_PEDESTRIANS):
        if random.choice([True, False]):
            t = threading.Thread(target=pedestrian_A_thread, args=(i,))
        else:
            t = threading.Thread(target=pedestrian_B_thread, args=(i,))
        threads.append(t)
        t.start()

    # Αναμονή για τερματισμό
    for t in threads:
        t.join()

    print("--- Τέλος Προσομοίωσης ---")