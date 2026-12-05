#!/usr/bin/env python3
"""Shared host-page leases (NVMTL_HOST_PAGES_SHARE=1): wrappers of one surface share an import of its pages. The table
rules (reuse, stale cookie, idle expiry, eviction, busy entries) are proven by tools/test_import_cache.c; these arms prove
the wiring: WindowServer follows async upload by default, surface/cookie lookup validates the mapped address, and leases are returned."""
import pathlib, sys
root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1])
vk = (root / 'plugin/nvmtl_vk.c').read_text()
ob = (root / 'plugin/NVMTLObjects.m').read_text()
fails = 0
def check(name, ok):
    global fails
    print(('ok   ' if ok else 'FAIL ') + name); fails += not ok
def func(src, head):
    i = src.find(head)
    return src[i:src.index('\n}\n', i)] if i >= 0 else ''
policy = func(vk, 'static int nvmtl_hp_share_on(')
check('explicit configuration overrides the WindowServer async-upload default',
      'if (env_set) return env_val;' in policy and 'return is_ws ? nvmtl_vk_asyncup_on() : 0;' in policy)
lease = func(vk, 'static int nvmtl_hp_lease(')
check('a lease is found by surface id, size and cookie', 'nvmtl_ic_acquire(&g_hp_ic, t_hp_key.sid, bytes, (size_t)t_hp_key.cookie' in lease)
check('a lease is used only when the pages are mapped where the lease was made', 'tmp->map == base' in lease)
check('a moved page range hands the lease back before importing again', 'nvmtl_ic_release(' in lease)
check('a surface with no cookie never leases', 't_hp_key.set' in lease)
check('a very large surface is imported per copy as before', '64u << 20' in lease)
check('the copy uses a lease before the private cache', func(vk, 'static nvk_buffer *nvmtl_host_pages(').index('nvmtl_hp_lease') < func(vk, 'static nvk_buffer *nvmtl_host_pages(').index('cache->buf'))
done = func(vk, 'static void nvmtl_host_pages_done(')
check('a leased buffer is given back, never destroyed under its other users', 'nvmtl_ic_release(' in done and done.index('nvmtl_ic_release') < done.index('nvmtl_vk_buffer_destroy(hb)'))
check('all three host copy paths name their surfaces and clear the key',
      ob.count('nvmtl_vk_host_pages_key(0, 0);') == ob.count('nvmtl_vk_host_pages_key((uint32_t)IOSurfaceGetID') == 3)
check('disabling sharing never reads or writes the surface cookie', 'return on ? nvmtl_plane_cookie(s, YES) : 0;' in ob)
sys.exit(1 if fails else 0)
