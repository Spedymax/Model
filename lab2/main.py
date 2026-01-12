import simpy
import random
import statistics


# Завдання 1: Конвеєрна система з 5 пристроями
def task1():
    print("\n" + "=" * 50)
    print("ЗАВДАННЯ 1: Конвеєрна система")
    print("5 пристроїв, 4 деталі/хв, обслуговування 1 хв")
    print("=" * 50)

    SIM_TIME = 1000
    ARRIVAL_INTERVAL = 0.25  # 4 деталі за хвилину
    SERVICE_MEAN = 1.0
    TRAVEL_TIME = 1.0
    RETURN_DELAY = 5.0
    NUM_DEVICES = 5

    wait_times = []
    device_usage = {i: 0 for i in range(NUM_DEVICES)}

    def detail_process(env, devices):
        arrival = env.now
        idx = 0
        while True:
            device = devices[idx]
            if device.count < device.capacity:
                with device.request() as req:
                    yield req
                    service = random.expovariate(1.0 / SERVICE_MEAN)
                    yield env.timeout(service)
                    device_usage[idx] += service
                    wait_times.append(env.now - arrival)
                    return
            else:
                if idx < NUM_DEVICES - 1:
                    yield env.timeout(TRAVEL_TIME)
                    idx += 1
                else:
                    yield env.timeout(RETURN_DELAY)
                    idx = 0

    def arrivals(env, devices):
        i = 0
        while True:
            yield env.timeout(ARRIVAL_INTERVAL)
            i += 1
            env.process(detail_process(env, devices))

    random.seed(42)
    env = simpy.Environment()
    devices = [simpy.Resource(env, capacity=1) for _ in range(NUM_DEVICES)]
    env.process(arrivals(env, devices))
    env.run(until=SIM_TIME)

    print(f"Час моделювання: {SIM_TIME} хв")
    print(f"Оброблено деталей: {len(wait_times)}")
    print(f"Середній час перебування: {statistics.mean(wait_times):.2f} хв")
    print("Завантаження пристроїв:")
    for i, usage in device_usage.items():
        print(f"  Пристрій {i+1}: {usage/SIM_TIME*100:.2f}%")


# Завдання 2: ГВС з 2 верстатами та 3 роботами
def task2():
    print("\n" + "=" * 50)
    print("ЗАВДАННЯ 2: Гнучка виробнича система")
    print("2 верстати, 3 роботи, порівняння стратегій")
    print("=" * 50)

    SIM_TIME = 3600 * 8  # 8 годин
    ARRIVAL_MEAN = 40.0
    MOVE_TIMES = [6, 7, 5]
    GRIP_MEAN = 8.0
    GRIP_DEV = 1.0
    CNC1_MEAN = 60.0
    CNC1_STD = 10.0
    CNC2_MEAN = 100.0

    def grip_time():
        return random.uniform(GRIP_MEAN - GRIP_DEV, GRIP_MEAN + GRIP_DEV)

    def cnc1_time():
        return max(0, random.normalvariate(CNC1_MEAN, CNC1_STD))

    def cnc2_time():
        return random.expovariate(1.0 / CNC2_MEAN)

    class FMS:
        def __init__(self, env, strategy):
            self.env = env
            self.strategy = strategy
            self.finished = 0
            self.cnc1 = simpy.Resource(env, capacity=3)
            self.cnc2 = simpy.Resource(env, capacity=3)
            if strategy == 1:
                self.robot1 = simpy.Resource(env, capacity=1)
                self.robot2 = simpy.Resource(env, capacity=1)
                self.robot3 = simpy.Resource(env, capacity=1)
            else:
                self.robots = simpy.Resource(env, capacity=3)

        def get_robot(self, stage):
            if self.strategy == 1:
                if stage == 0:
                    return self.robot1.request()
                elif stage == 1:
                    return self.robot2.request()
                else:
                    return self.robot3.request()
            return self.robots.request()

        def release_robot(self, req, stage):
            if self.strategy == 1:
                if stage == 0:
                    self.robot1.release(req)
                elif stage == 1:
                    self.robot2.release(req)
                else:
                    self.robot3.release(req)
            else:
                self.robots.release(req)

        def process_part(self):
            # Етап 1: вхід -> верстат 1
            req1 = self.get_robot(0)
            yield req1
            yield self.env.timeout(grip_time() + MOVE_TIMES[0] + grip_time())
            req_cnc1 = self.cnc1.request()
            yield req_cnc1
            self.release_robot(req1, 0)
            yield self.env.timeout(cnc1_time())

            # Етап 2: верстат 1 -> верстат 2
            req2 = self.get_robot(1)
            yield req2
            yield self.env.timeout(grip_time())
            self.cnc1.release(req_cnc1)
            yield self.env.timeout(MOVE_TIMES[1] + grip_time())
            req_cnc2 = self.cnc2.request()
            yield req_cnc2
            self.release_robot(req2, 1)
            yield self.env.timeout(cnc2_time())

            # Етап 3: верстат 2 -> склад
            req3 = self.get_robot(2)
            yield req3
            yield self.env.timeout(grip_time())
            self.cnc2.release(req_cnc2)
            yield self.env.timeout(MOVE_TIMES[2] + grip_time())
            self.release_robot(req3, 2)

            self.finished += 1

    def arrivals(env, fms):
        while True:
            yield env.timeout(random.expovariate(1.0 / ARRIVAL_MEAN))
            env.process(fms.process_part())

    def run_sim(strategy):
        random.seed(42)
        env = simpy.Environment()
        fms = FMS(env, strategy)
        env.process(arrivals(env, fms))
        env.run(until=SIM_TIME)
        return fms.finished

    res1 = run_sim(1)
    res2 = run_sim(2)

    print(f"Час моделювання: {SIM_TIME} сек ({SIM_TIME//3600} год)")
    print(f"Стратегія 1 (закріплені роботи): {res1} деталей")
    print(f"Стратегія 2 (спільний пул): {res2} деталей")
    if res2 > res1:
        print("Висновок: Стратегія 2 краща")
    else:
        print("Висновок: Стратегія 1 краща")


# Завдання 3: Автобусна зупинка
def task3():
    print("\n" + "=" * 50)
    print("ЗАВДАННЯ 3: Автобусна зупинка")
    print("2 маршрутки, пошук оптимальної місткості")
    print("=" * 50)

    SIM_TIME = 600  # 10 годин
    MAX_QUEUE = 30
    PASS_INTERVAL = 0.5
    PASS_DEV = 0.2
    BUS_A = (20, 5, 5, 1)  # рейс, відх, розвант, відх
    BUS_B = (30, 5, 5, 1)

    class BusStop:
        def __init__(self, env, n_seats):
            self.env = env
            self.n = n_seats
            self.queue = []
            self.bus_a_here = False
            self.wait_times = []
            self.transported = 0
            self.lost = 0

        def passengers(self):
            while True:
                yield self.env.timeout(random.uniform(PASS_INTERVAL - PASS_DEV, PASS_INTERVAL + PASS_DEV))
                if len(self.queue) > MAX_QUEUE:
                    self.lost += 1
                else:
                    self.queue.append(self.env.now)

        def bus(self, trip_mean, trip_dev, unload_mean, unload_dev, is_a):
            while True:
                if is_a:
                    self.bus_a_here = True

                # Чекаємо n пасажирів
                while len(self.queue) < self.n:
                    yield self.env.timeout(0.1)
                    if not is_a and self.bus_a_here:
                        while self.bus_a_here:
                            yield self.env.timeout(0.1)

                if not is_a and self.bus_a_here:
                    while self.bus_a_here:
                        yield self.env.timeout(0.1)

                # Посадка
                for _ in range(self.n):
                    arr = self.queue.pop(0)
                    self.wait_times.append(self.env.now - arr)
                self.transported += self.n

                if is_a:
                    self.bus_a_here = False

                # Рейс туди-назад
                trip = random.uniform(trip_mean - trip_dev, trip_mean + trip_dev)
                unload = random.uniform(unload_mean - unload_dev, unload_mean + unload_dev)
                yield self.env.timeout(trip + unload + trip + unload)

    def run_scenario(n):
        random.seed(42)
        env = simpy.Environment()
        sim = BusStop(env, n)
        env.process(sim.passengers())
        env.process(sim.bus(*BUS_A, True))
        env.process(sim.bus(*BUS_B, False))
        env.run(until=SIM_TIME)
        avg_wait = statistics.mean(sim.wait_times) if sim.wait_times else 0
        return avg_wait, sim.lost

    print(f"{'N':<5} | {'Сер.час (хв)':<15} | {'Втрачено':<10}")
    print("-" * 40)

    results = {}
    for n in range(10, 26):
        avg, lost = run_scenario(n)
        results[n] = avg
        print(f"{n:<5} | {avg:<15.2f} | {lost:<10}")

    best = min(results, key=results.get)
    print("-" * 40)
    print(f"Оптимум: N={best}, час очікування={results[best]:.2f} хв")


# Завдання 4: Управління запасами
def task4():
    print("\n" + "=" * 50)
    print("ЗАВДАННЯ 4: Управління запасами холодильників")
    print("=" * 50)

    SIM_WEEKS = 1000
    DEMAND_MEAN = 0.2
    REVIEW_PERIOD = 4.0
    DELIVERY_TIME = 3.0
    TARGET = 72
    REORDER = 18
    PROB_LEAVE = 0.8

    class Inventory:
        def __init__(self, env):
            self.env = env
            self.stock = 72
            self.backlog = 0
            self.on_order = 0
            self.history = []
            self.lost_times = []

        def monitor(self):
            while True:
                self.history.append(self.stock)
                yield self.env.timeout(0.1)

        def demand(self):
            while True:
                yield self.env.timeout(random.expovariate(1.0 / DEMAND_MEAN))
                if self.stock > 0:
                    self.stock -= 1
                else:
                    if random.random() < PROB_LEAVE:
                        self.lost_times.append(self.env.now)
                    else:
                        self.backlog += 1

        def review(self):
            while True:
                yield self.env.timeout(REVIEW_PERIOD)
                position = self.stock + self.on_order - self.backlog
                if position <= REORDER:
                    qty = TARGET - position
                    if qty > 0:
                        self.env.process(self.delivery(qty))

        def delivery(self, qty):
            self.on_order += qty
            yield self.env.timeout(DELIVERY_TIME)
            self.on_order -= qty
            while self.backlog > 0 and qty > 0:
                self.backlog -= 1
                qty -= 1
            self.stock += qty

    random.seed(42)
    env = simpy.Environment()
    inv = Inventory(env)
    env.process(inv.demand())
    env.process(inv.review())
    env.process(inv.monitor())
    env.run(until=SIM_WEEKS)

    avg_stock = statistics.mean(inv.history)

    intervals = []
    for i in range(1, len(inv.lost_times)):
        intervals.append(inv.lost_times[i] - inv.lost_times[i-1])
    avg_interval = statistics.mean(intervals) if intervals else float('inf')

    print(f"Час моделювання: {SIM_WEEKS} тижнів")
    print(f"Середній запас: {avg_stock:.2f} шт")
    print(f"Втрачених продажів: {len(inv.lost_times)}")
    print(f"Середній інтервал між втратами: {avg_interval:.4f} тижнів")


if __name__ == "__main__":
    print("Комп'ютерний практикум 5")
    print("Мережі Петрі")

    task1()
    task2()
    task3()
    task4()

    print("\nВсі завдання виконано!")
