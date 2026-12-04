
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
