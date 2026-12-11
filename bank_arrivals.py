
import random

number_of_customers = 100

inter_arrival_times = [0, 1, 2, 3]
cumulative_probabilities = [0.15, 0.40, 0.65, 1.00]

# Temporary queue for testing only.
# Person 2 will connect this to the real Drive-in queue.
drive_in_queue = []

# Inter-arrival time function
def get_inter_arrival_time(random_number):
    for i in range(len(cumulative_probabilities)):
        if random_number <= cumulative_probabilities[i]:
            return inter_arrival_times[i]

    return inter_arrival_times[-1]

# Drive-in queue length function
def get_drive_in_queue_length():
    return len(drive_in_queue)

# Customer route function
def choose_route(customer_type, drive_in_queue_count):

    if customer_type == "Customer Service":
        return "Customer Service"

    elif drive_in_queue_count < 2:
        return "Drive-in"

    else:
        return "Inside Teller"

# Main simulation function
def generate_customers():

    customers = []
    current_time = 0

    for customer_id in range(1, number_of_customers + 1):

        if customer_id > 1:
            random_number = random.random()
            inter_arrival = get_inter_arrival_time(random_number)
            current_time += inter_arrival

        # Determine customer type
        type_random_number = random.random()

        if type_random_number <= 0.30:
            customer_type = "Customer Service"
        else:
            customer_type = "Teller"

        # Determine customer route
        if customer_type == "Customer Service":
            route = choose_route(customer_type, 0)

        else:
            drive_in_queue_count = get_drive_in_queue_length()
            route = choose_route(customer_type, drive_in_queue_count)

        # Store customer information
        customer = {
            "id": customer_id,
            "arrival_time": current_time,
            "type": customer_type,
            "route": route
        }

        customers.append(customer)

        # Print customer information
        print(
            f"Customer {customer_id:>3} | "
            f"Arrival: {current_time:>3} | "
            f"Type: {customer_type:<16} | "
            f"Route: {route}"
        )

    return customers


if __name__ == "__main__":
    customers = generate_customers()



service_times = {
    "Drive-in": [2, 3, 4, 5],
    "Inside Teller": [2, 4, 6, 8],
    "Customer Service": [4, 6, 8, 10],
}

service_cumulative_probabilities = {
    "Drive-in": [0.20, 0.55, 0.85, 1.00],
    "Inside Teller": [0.20, 0.50, 0.80, 1.00],
    "Customer Service": [0.20, 0.55, 0.85, 1.00],
}


def get_service_time(route, random_number=None):
    """حساب وقت الخدمة للعميل حسب مساره والجدول الاحتمالي الخاص به"""
    if random_number is None:
        random_number = random.random()

    times = service_times[route]
    cum_probs = service_cumulative_probabilities[route]

    for i in range(len(cum_probs)):
        if random_number <= cum_probs[i]:
            return times[i]

    return times[-1]


class ServiceQueue:
    """طابور خدمة يعتمد على مبدأ FIFO ويتتبع بدء وانتهاء الخدمة والانتظار"""

    def __init__(self, name):
        self.name = name
        self.waiting_queue = deque()
        self.server_busy_until = 0
        self.records = []

    def current_length(self):
        return len(self.waiting_queue)

    def enqueue(self, customer, enqueue_time):
        entry = {
            "customer": customer,
            "enqueue_time": enqueue_time,
        }
        self.waiting_queue.append(entry)

    def process_until(self, up_to_time):
        """تشغيل الطابور وتقديم الخدمة للعملاء حتى لحظة زمنية محددة"""
        while self.waiting_queue:
            next_entry = self.waiting_queue[0]
            cust = next_entry["customer"]
            enq_time = next_entry["enqueue_time"]

            # لا تبدأ الخدمة قبل وصول العميل إلى الطابور
            earliest_start = max(self.server_busy_until, enq_time)
            if earliest_start > up_to_time:
                break

            self.waiting_queue.popleft()
            service_duration = get_service_time(self.name)
            start_service = earliest_start
            end_service = start_service + service_duration
            wait_time = start_service - enq_time
            self.server_busy_until = end_service

            record = {
                "customer_id": cust["id"],
                "type": cust["type"],
                "route": self.name,
                "arrival_time": cust["arrival_time"],
                "enqueue_time": enq_time,
                "wait_time": wait_time,
                "start_service": start_service,
                "service_time": service_duration,
                "end_service": end_service,
            }
            self.records.append(record)
            cust.setdefault("visits", []).append(record)


def simulate_bank_queues(customers):
    """محاكاة انتقال العملاء بين طوابير Drive-in و Inside Teller و Customer Service"""
    # ربط القائمة drive_in_queue لتعكس عدد المنتظرين الفعلي في Drive-in
    drive_in_queue.clear()

    queues = {
        "Drive-in": ServiceQueue("Drive-in"),
        "Inside Teller": ServiceQueue("Inside Teller"),
        "Customer Service": ServiceQueue("Customer Service"),
    }

    def sync_drive_in_view():
        drive_in_queue[:] = [entry["customer"] for entry in queues["Drive-in"].waiting_queue]

    def advance_all_queues(target_time):
        for q in queues.values():
            q.process_until(target_time)
        sync_drive_in_view()

    for cust in customers:
        arrival = cust["arrival_time"]

        # تحديث حالة جميع الطوابير حتى لحظة وصول العميل الحالي
        advance_all_queues(arrival)

        # التحقق من صحة المسار لحظة الوصول الفعلي
        if cust["type"] == "Customer Service":
            actual_route = choose_route("Customer Service", 0)
        else:
            actual_route = choose_route(cust["type"], get_drive_in_queue_length())

        cust["route"] = actual_route
        queues[actual_route].enqueue(cust, arrival)
        sync_drive_in_view()

    # إنهاء خدمة جميع العملاء المتبقين في الطوابير بعد وصول آخر عميل
    max_time = max(
        [c["arrival_time"] for c in customers]
        + [q.server_busy_until for q in queues.values()],
        default=0,
    )
    while any(q.waiting_queue for q in queues.values()):
        next_times = [
            max(q.server_busy_until, q.waiting_queue[0]["enqueue_time"])
            for q in queues.values()
            if q.waiting_queue
        ]
        max_time = max(max_time, min(next_times))
        advance_all_queues(max_time)

    return queues


def print_service_summary(queues):
    """طباعة ملخص الأداء والانتظار لكل طابور"""
    print("\n" + "=" * 75)
    print("BANK QUEUES & SERVICE SUMMARY")
    print("=" * 75)

    for route_name, q in queues.items():
        recs = q.records
        total_served = len(recs)
        avg_wait = sum(r["wait_time"] for r in recs) / total_served if total_served else 0.0
        avg_service = sum(r["service_time"] for r in recs) / total_served if total_served else 0.0
        finish_time = q.server_busy_until

        print(
            f"Queue: {route_name:<16} | "
            f"Served: {total_served:>3} | "
            f"Avg Wait: {avg_wait:>5.2f} | "
            f"Avg Service: {avg_service:>5.2f} | "
            f"Finish Time: {finish_time:>4}"
        )


if __name__ == "__main__":
    customers = generate_customers()
    queues = simulate_bank_queues(customers)
    print_service_summary(queues)
