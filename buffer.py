from collections.abc import Iterator

class Buffer[T]:
    def __init__(self, initial_capacity: int = 16) -> None:
        if initial_capacity < 1:
            raise ValueError("initial_capacity must be at least 1")
        self._queue: list[T | None] = [None] * initial_capacity

        self._capacity: int = initial_capacity
        self._front: int = 0
        self._size: int = 0

    def __iter__(self) -> Iterator[T]:
        for offset in range(self._size):
            index = (self._front + offset) % self._capacity
            item = self._queue[index]
            if item is None: raise ValueError("Error, buffer corrupted")
            yield item

    def __len__(self) -> int:
        return self._size

    def _grow(self) -> None:
        new_queue: list[T | None] = [None] * (self._capacity * 2)
        i = 0
        for item in self:
            new_queue[i] = item
            i += 1

        self._capacity *= 2
        self._queue = new_queue
        self._front = 0

    def is_empty(self) -> bool:
        return (self._size == 0)

    def enqueue(self, item: T) -> None:
        if item is None:
            raise ValueError("Error, can't enqueue and attribute of type None")
        if self._size == self._capacity:
            self._grow()
        self._queue[(self._front + self._size) % self._capacity] = item
        self._size += 1

    def dequeue(self) -> T:
        if self.is_empty():
            raise IndexError("Error, queue is empty")

        item = self._queue[self._front]
        if item is None:
            raise ValueError("Error, queue is corrupted")
        self._queue[self._front] = None
        self._front = (self._front + 1) % self._capacity
        self._size -= 1

        return item

    def peek_front(self) -> T:
        if self.is_empty():
            raise IndexError("Error, queue is empty")

        item = self._queue[self._front]
        if item is None:
            raise ValueError("Error, queue is corrupted")

        return item

    def peek_rear(self) -> T:
        if self.is_empty():
            raise IndexError("Error, queue is empty")

        rear_index = (self._front + self._size - 1) % self._capacity
        item = self._queue[rear_index]
        if item is None:
            raise ValueError("Error, queue is corrupted")

        return item

    def all_elements(self) -> list[T]:
        all_elements: list[T] = []
        for item in self:
            all_elements.append(item)

        return all_elements
