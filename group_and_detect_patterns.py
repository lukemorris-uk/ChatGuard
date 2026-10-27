from message import Message
from user_table import UserTable
from graph import InteractionGraph
from datetime import datetime, timedelta
from window import Window, WindowSnapshot, Episode

def build_user_profiles(messages: list[Message], table_size) -> UserTable:
    user_profiles = UserTable(table_size)

    for message in messages:
        user_profiles.add_message(message)

    return user_profiles

def build_interaction_graph(messages: list[Message]):
    interaction_graph = InteractionGraph()

    for message in messages:
        if message.mentions:
            for mention in message.mentions:
                interaction_graph.add_interaction(message.user_id, mention, message.score.top_score, message.message_id, message.score.flagged)

    return interaction_graph

def spike_threshold(rates: list[float], std_mult: float) -> float:
    if not rates:
        raise ValueError("Error, empty rates list")
    total_rates_squared: float = 0.0
    total_rates: float = 0.0

    for rate in rates:
        total_rates_squared += (rate ** 2)
        total_rates += rate
    mean_of_squares = total_rates_squared/len(rates)
    mean = (total_rates/len(rates))
    square_of_mean = mean ** 2
    variance = max(0.0, (mean_of_squares - square_of_mean))
    std = variance ** 0.5

    return (mean + std*std_mult)

def merge_by_time(left: list[Message], right: list[Message]) -> list[Message]:
    result: list[Message] = []
    i = j = 0

    while i < len(left) and j < len(right):
        if left[i].timestamp <= right[j].timestamp:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    result.extend(left[i:])
    result.extend(right[j:])

    return result

def sort_by_time(messages: list[Message]) -> list[Message]:
    if len(messages) <= 1:
        return messages

    mid = len(messages) // 2
    left_half = messages[:mid]
    right_half = messages[mid:]

    sorted_left = sort_by_time(left_half)
    sorted_right = sort_by_time(right_half)

    return merge_by_time(sorted_left, sorted_right)

def collect_snapshots(messages: list[Message], duration: timedelta, min_messages: int) -> list[WindowSnapshot]:
    window = Window(duration)
    snapshots: list[WindowSnapshot] = []
    for message in messages:
        window.add_message(message)
        window.dequeue_expired(message.timestamp)
        if window.message_count() >= min_messages:
            snapshots.append(window.save_window())

    return snapshots

def detect_spikes(snapshots: list[WindowSnapshot], threshold: float) -> list[WindowSnapshot]:
    spikes: list[WindowSnapshot] = []

    for snapshot in snapshots:
        if snapshot.toxicity_rate() > threshold:
            spikes.append(snapshot)

    return spikes

def merge_overlapping_spikes(spikes: list[WindowSnapshot]) -> list[tuple[datetime, datetime]]:
    if not spikes:
        return []

    episode_intervals: list[tuple[datetime, datetime]] = []
    current_start: datetime = spikes[0].start_time
    current_end: datetime = spikes[0].end_time

    for spike in spikes:
        if spike.start_time <= current_end:
            current_end = max(spike.end_time, current_end)
        else:
            episode_intervals.append((current_start, current_end))
            current_start = spike.start_time
            current_end = spike.end_time
    episode_intervals.append((current_start, current_end))

    return episode_intervals

def build_episodes(sorted_messages: list[Message], intervals: list[tuple[datetime, datetime]]) -> list[Episode]:
    if not intervals:
        return []

    episodes: list[Episode] = []
    interval_index = 0
    interval_start: datetime = intervals[interval_index][0]
    interval_end: datetime = intervals[interval_index][1]
    message_count: int = 0
    flagged_count: int = 0
    message_ids: list[int] = []
    message_index = 0

    while message_index < len(sorted_messages):
        m = sorted_messages[message_index]

        if m.timestamp >= interval_start and m.timestamp <= interval_end:
            message_count += 1
            if m.score.flagged:
                flagged_count += 1
            message_ids.append(m.message_id)
            message_index += 1
        elif m.timestamp < interval_start:
            message_index += 1
        elif m.timestamp > interval_end:
            episodes.append(Episode(interval_start, interval_end, message_count, flagged_count, message_ids))
            interval_index += 1
            if interval_index >= len(intervals):
                break
            interval_start = intervals[interval_index][0]
            interval_end = intervals[interval_index][1]
            message_count = 0
            flagged_count = 0
            message_ids = []
    else:
        episodes.append(Episode(interval_start, interval_end, message_count, flagged_count, message_ids))

    return episodes

def rolling_window_analysis(messages: list[Message], duration: timedelta, min_messages: int, std_mult: float) -> list[Episode]:
    sorted_messages = sort_by_time(messages)
    snapshots = collect_snapshots(sorted_messages, duration, min_messages)
    if not snapshots:
        return []
    rates: list[float] = []
    for snapshot in snapshots:
        rates.append(snapshot.toxicity_rate())
    threshold = spike_threshold(rates, std_mult)
    spikes = detect_spikes(snapshots, threshold)
    intervals = merge_overlapping_spikes(spikes)
    episodes = build_episodes(sorted_messages, intervals)
    return episodes
