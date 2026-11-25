/* One WindowServer ramp-up hint when input resumes. RM handles sustained clock scaling. */
#ifndef NVMTL_GPU_BOOST_H
#define NVMTL_GPU_BOOST_H

#include <stdbool.h>
#include <stdint.h>

#define NVMTL_BOOST_HID_POLL_NS UINT64_C(32000000)
#define NVMTL_BOOST_RECENT_INPUT_NS UINT64_C(100000000)
#define NVMTL_BOOST_LEASE_NS UINT64_C(1000000000)

struct nvmtl_gpu_boost {
    uint64_t last_sample_ns, lease_until_ns;
    bool recent_input;
};

static inline bool
nvmtl_boost_poll_hid(const struct nvmtl_gpu_boost *s, uint64_t now)
{
    return !s->last_sample_ns || now - s->last_sample_ns >= NVMTL_BOOST_HID_POLL_NS;
}

static inline bool
nvmtl_boost_note_hid(struct nvmtl_gpu_boost *s, uint64_t now, uint64_t idle_ns)
{
    const bool recent = idle_ns < NVMTL_BOOST_RECENT_INPUT_NS;
    // Sampling stops along with submissions, so a long gap also rearms the ramp-up hint.
    const bool starting = recent && (!s->recent_input || now - s->last_sample_ns >= NVMTL_BOOST_LEASE_NS);
    s->recent_input = recent;
    s->last_sample_ns = now;
    if (!starting || now < s->lease_until_ns)
        return false;
    s->lease_until_ns = now + NVMTL_BOOST_LEASE_NS;
    return true;
}

#endif
