import random
import math


# Функції для генерації випадкових чисел
def exp(mean):
    a = 0
    while a == 0:
        a = random.random()
    return -mean * math.log(a)


def uniform(min_val, max_val):
    a = 0
    while a == 0:
        a = random.random()
    return min_val + a * (max_val - min_val)


def norm(mean, dev):
    return random.gauss(mean, dev)


# Базовий клас елемента
class Element:
    next_id = 0

    def __init__(self, delay=1.0, name=None):
        self.delay = delay
        self.delay_dev = 0
        self.distribution = "exp"
        self.tcurr = 0
        self.tnext = float('inf')
        self.state = 0
        self.quantity = 0
        self.id = Element.next_id
        Element.next_id += 1
        self.name = name if name else f"element{self.id}"
        self.next_element = None
        self.next_elements = []  # для розгалуження

    def get_delay(self):
        if self.distribution == "exp":
            return exp(self.delay)
        elif self.distribution == "norm":
            return norm(self.delay, self.delay_dev)
        elif self.distribution == "unif":
            return uniform(self.delay, self.delay_dev)
        return self.delay

    def in_act(self):
        pass

    def out_act(self):
        self.quantity += 1

    def get_next_element(self):
        if self.next_elements:
            r = random.random()
            cumulative = 0
            for elem, prob in self.next_elements:
                cumulative += prob
                if r < cumulative:
                    return elem
            return self.next_elements[-1][0]
        return self.next_element

    def add_next_element(self, elem, prob=1.0):
        self.next_elements.append((elem, prob))

    def print_result(self):
        print(f"{self.name}: quantity = {self.quantity}")

    def print_info(self):
        print(f"{self.name}: state={self.state}, quantity={self.quantity}, tnext={self.tnext:.3f}")

    def do_statistics(self, delta):
        pass


# Генератор вимог
class Create(Element):
    def __init__(self, delay, name=None):
        super().__init__(delay, name)
        self.name = name if name else "CREATE"
        self.tnext = 0  # починаємо з події Create

    def out_act(self):
        super().out_act()
        self.tnext = self.tcurr + self.get_delay()
        next_elem = self.get_next_element()
        if next_elem:
            next_elem.in_act()


# Пристрій обслуговування
class Process(Element):
    def __init__(self, delay, name=None, channels=1):
        super().__init__(delay, name)
        self.name = name if name else "PROCESS"
        self.queue = 0
        self.max_queue = float('inf')
        self.failure = 0
        self.mean_queue = 0
        self.total_busy_time = 0
        self.channels = channels
        self.busy_channels = 0
        self.channel_tnext = [float('inf')] * channels

    def in_act(self):
        if self.busy_channels < self.channels:
            self.busy_channels += 1
            for i in range(self.channels):
                if self.channel_tnext[i] == float('inf'):
                    self.channel_tnext[i] = self.tcurr + self.get_delay()
                    break
            self._update_tnext()
        else:
            if self.queue < self.max_queue:
                self.queue += 1
            else:
                self.failure += 1

    def out_act(self):
        super().out_act()
        for i in range(self.channels):
            if self.channel_tnext[i] == self.tcurr:
                self.channel_tnext[i] = float('inf')
                self.busy_channels -= 1
                if self.queue > 0:
                    self.queue -= 1
                    self.busy_channels += 1
                    self.channel_tnext[i] = self.tcurr + self.get_delay()
                break
        self._update_tnext()
        next_elem = self.get_next_element()
        if next_elem:
            next_elem.in_act()

    def _update_tnext(self):
        self.tnext = min(self.channel_tnext)
        self.state = 1 if self.busy_channels > 0 else 0

    def do_statistics(self, delta):
        self.mean_queue += self.queue * delta
        self.total_busy_time += self.busy_channels * delta

    def get_utilization(self, total_time):
        if total_time > 0 and self.channels > 0:
            return self.total_busy_time / (total_time * self.channels)
        return 0

    def print_result(self):
        super().print_result()
        print(f"  failure = {self.failure}")


# Вихід з системи
class Dispose(Element):
    def __init__(self, name=None):
        super().__init__(0, name)
        self.name = name if name else "DISPOSE"
        self.tnext = float('inf')

    def in_act(self):
        self.quantity += 1

    def out_act(self):
        pass


# Модель
class Model:
    def __init__(self, elements):
        self.elements = elements
        self.tcurr = 0
        self.tnext = 0
        self.event_id = 0

    def simulate(self, time, print_events=False):
        while self.tcurr < time:
            self.tnext = float('inf')
            for elem in self.elements:
                if elem.tnext < self.tnext:
                    self.tnext = elem.tnext
                    self.event_id = elem.id

            if print_events:
                print(f"Event in {self.elements[self.event_id].name}, time = {self.tnext:.3f}")

            delta = self.tnext - self.tcurr
            for elem in self.elements:
                elem.do_statistics(delta)

            self.tcurr = self.tnext
            for elem in self.elements:
                elem.tcurr = self.tcurr

            self.elements[self.event_id].out_act()

            for elem in self.elements:
                if elem.tnext == self.tcurr and elem.id != self.event_id:
                    elem.out_act()

        self.print_result()

    def print_result(self):
        print("\n" + "=" * 40)
        print("РЕЗУЛЬТАТИ")
        print("=" * 40)
        for elem in self.elements:
            elem.print_result()
            if isinstance(elem, Process):
                print(f"  mean queue = {elem.mean_queue / self.tcurr:.4f}")
                print(f"  utilization = {elem.get_utilization(self.tcurr):.4f}")
        print("=" * 40)


# Завдання 1-2: проста модель
def task1_2():
    print("\n" + "=" * 50)
    print("ЗАВДАННЯ 1-2: Проста модель")
    print("CREATE -> PROCESS -> DISPOSE")
    print("=" * 50)

    Element.next_id = 0

    c = Create(2.0, "CREATE")
    p = Process(1.0, "PROCESS")
    d = Dispose("DISPOSE")

    c.next_element = p
    p.next_element = d
    p.max_queue = 5

    model = Model([c, p, d])
    model.simulate(1000)


# Завдання 3: три процеси послідовно
def task3():
    print("\n" + "=" * 50)
    print("ЗАВДАННЯ 3: Три процеси")
    print("CREATE -> P1 -> P2 -> P3 -> DISPOSE")
    print("=" * 50)

    Element.next_id = 0

    c = Create(2.0, "CREATE")
    p1 = Process(0.5, "PROCESS1")
    p2 = Process(0.8, "PROCESS2")
    p3 = Process(0.6, "PROCESS3")
    d = Dispose("DISPOSE")

    c.next_element = p1
    p1.next_element = p2
    p2.next_element = p3
    p3.next_element = d

    p1.max_queue = 5
    p2.max_queue = 5
    p3.max_queue = 5

    model = Model([c, p1, p2, p3, d])
    model.simulate(1000)


# Завдання 4: верифікація
def task4():
    print("\n" + "=" * 50)
    print("ЗАВДАННЯ 4: Верифікація")
    print("=" * 50)

    experiments = [
        (2.0, [0.5, 0.8, 0.6], [5, 5, 5], 1000, "Базовий"),
        (1.0, [0.5, 0.8, 0.6], [5, 5, 5], 1000, "Швидке надходження"),
        (4.0, [0.5, 0.8, 0.6], [5, 5, 5], 1000, "Повільне надходження"),
        (2.0, [1.0, 1.6, 1.2], [5, 5, 5], 1000, "Повільне обслуг."),
        (2.0, [0.5, 0.8, 0.6], [2, 2, 2], 1000, "Короткі черги"),
    ]

    print(f"{'Варіант':<25} | {'Створено':>8} | {'Відмови':>8} | {'Завант.':>8}")
    print("-" * 60)

    for c_del, p_del, queues, sim_time, desc in experiments:
        Element.next_id = 0

        c = Create(c_del, "CREATE")
        p1 = Process(p_del[0], "P1")
        p2 = Process(p_del[1], "P2")
        p3 = Process(p_del[2], "P3")
        d = Dispose("DISPOSE")

        c.next_element = p1
        p1.next_element = p2
        p2.next_element = p3
        p3.next_element = d

        p1.max_queue = queues[0]
        p2.max_queue = queues[1]
        p3.max_queue = queues[2]

        elements = [c, p1, p2, p3, d]

        tcurr = 0
        while tcurr < sim_time:
            tnext = float('inf')
            event_id = 0
            for elem in elements:
                if elem.tnext < tnext:
                    tnext = elem.tnext
                    event_id = elem.id

            delta = tnext - tcurr
            for elem in elements:
                elem.do_statistics(delta)

            tcurr = tnext
            for elem in elements:
                elem.tcurr = tcurr

            elements[event_id].out_act()

        failures = p1.failure + p2.failure + p3.failure
        util = (p1.get_utilization(tcurr) + p2.get_utilization(tcurr) + p3.get_utilization(tcurr)) / 3
        print(f"{desc:<25} | {c.quantity:>8} | {failures:>8} | {util:>8.4f}")


# Завдання 5: багатоканальність
def task5():
    print("\n" + "=" * 50)
    print("ЗАВДАННЯ 5: Багатоканальність")
    print("=" * 50)

    print(f"{'Каналів':>8} | {'Оброблено':>10} | {'Відмови':>10} | {'Завант.':>10}")
    print("-" * 50)

    for channels in [1, 2, 3, 4, 5]:
        Element.next_id = 0

        c = Create(1.0, "CREATE")
        p = Process(2.0, "PROCESS", channels)
        d = Dispose("DISPOSE")

        c.next_element = p
        p.next_element = d
        p.max_queue = 5

        elements = [c, p, d]

        tcurr = 0
        while tcurr < 1000:
            tnext = float('inf')
            event_id = 0
            for elem in elements:
                if elem.tnext < tnext:
                    tnext = elem.tnext
                    event_id = elem.id

            delta = tnext - tcurr
            for elem in elements:
                elem.do_statistics(delta)

            tcurr = tnext
            for elem in elements:
                elem.tcurr = tcurr

            elements[event_id].out_act()

        print(f"{channels:>8} | {p.quantity:>10} | {p.failure:>10} | {p.get_utilization(tcurr):>10.4f}")


# Завдання 6: розгалуження
def task6():
    print("\n" + "=" * 50)
    print("ЗАВДАННЯ 6: Розгалуження та цикли")
    print("P1 -> 60% P2, 40% P3")
    print("P2 -> 90% DISPOSE, 10% назад до P1")
    print("=" * 50)

    Element.next_id = 0

    c = Create(2.0, "CREATE")
    p1 = Process(0.5, "PROCESS1")
    p2 = Process(0.8, "PROCESS2")
    p3 = Process(0.6, "PROCESS3")
    d = Dispose("DISPOSE")

    c.next_element = p1

    # P1 -> 60% P2, 40% P3
    p1.add_next_element(p2, 0.6)
    p1.add_next_element(p3, 0.4)

    # P2 -> 90% DISPOSE, 10% P1
    p2.add_next_element(d, 0.9)
    p2.add_next_element(p1, 0.1)

    p3.next_element = d

    p1.max_queue = 5
    p2.max_queue = 5
    p3.max_queue = 5

    model = Model([c, p1, p2, p3, d])
    model.simulate(1000)

    print(f"\nДодатково:")
    print(f"  Створено: {c.quantity}")
    print(f"  P1 обробив: {p1.quantity}")
    print(f"  P2 обробив: {p2.quantity}")
    print(f"  P3 обробив: {p3.quantity}")
    print(f"  Виведено: {d.quantity}")


if __name__ == "__main__":
    print("Комп'ютерний практикум 2")
    print("Імітаційне моделювання")

    task1_2()
    task3()
    task4()
    task5()
    task6()

