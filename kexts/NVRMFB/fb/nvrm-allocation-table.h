/*
 * Copyright (c) 2026 NullMoth Systems.
 * SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
 */
#pragma once
// Calls must hold the allocation gate (gVramLock). A cookie never repeats.
// Open-addressed power-of-2 hash table with backward-shift deletion (O(1) lookup/insert/remove, zero tombstones).
template<class Memory, unsigned Capacity> class NVRMAllocationTable {
    static_assert((Capacity & (Capacity - 1)) == 0, "Capacity must be a power of two");
    static constexpr unsigned kMask = Capacity - 1;
    struct Entry { Memory *memory; unsigned long long bytes, cookie; } entries[Capacity] = {};
    unsigned long long nextCookie = 1;
    unsigned count = 0;
    static unsigned hashSlot(Memory *memory) {
        unsigned long long x = (unsigned long long)(uintptr_t)memory;
        x ^= x >> 16;
        x *= 0x45d9f3bull;
        x ^= x >> 16;
        return (unsigned)x & kMask;
    }
public:
    unsigned long long insert(Memory *memory, unsigned long long bytes) {
        if (!memory || !bytes || nextCookie == ~0ULL || count >= (Capacity - (Capacity >> 2))) return 0;
        unsigned idx = hashSlot(memory);
        for (unsigned step = 0; step < Capacity; ++step) {
            Entry &e = entries[idx];
            if (!e.memory) {
                const unsigned long long cookie = nextCookie++;
                e = {memory, bytes, cookie};
                ++count;
                return cookie;
            }
            if (e.memory == memory) return 0;
            idx = (idx + 1) & kMask;
        }
        return 0;
    }
    unsigned long long size(Memory *memory, unsigned long long cookie) const {
        if (!memory || !cookie) return 0;
        unsigned idx = hashSlot(memory);
        for (unsigned step = 0; step < Capacity; ++step) {
            const Entry &e = entries[idx];
            if (!e.memory) return 0;
            if (e.memory == memory) return e.cookie == cookie ? e.bytes : 0;
            idx = (idx + 1) & kMask;
        }
        return 0;
    }
    bool remove(Memory *memory, unsigned long long cookie) {
        if (!memory || !cookie) return false;
        unsigned idx = hashSlot(memory);
        for (unsigned step = 0; step < Capacity; ++step) {
            if (!entries[idx].memory) return false;
            if (entries[idx].memory == memory) {
                if (entries[idx].cookie != cookie) return false;
                unsigned hole = idx;
                unsigned cur = (hole + 1) & kMask;
                while (entries[cur].memory) {
                    const unsigned want = hashSlot(entries[cur].memory);
                    if (((cur - want) & kMask) >= ((cur - hole) & kMask)) {
                        entries[hole] = entries[cur];
                        hole = cur;
                    }
                    cur = (cur + 1) & kMask;
                }
                entries[hole] = {};
                --count;
                return true;
            }
            idx = (idx + 1) & kMask;
        }
        return false;
    }
};
