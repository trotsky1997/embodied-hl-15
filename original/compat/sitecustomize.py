"""Private-to-child macOS compatibility for a pinned, externally acquired application.

The upstream simulator uses Linux anonymous file descriptors for an XML round-trip.
Give its exporter a real temporary path referencing the same FD's inode, then unlink
the name. No source modifications; no global settings or system installs.
"""
import os
import sys
if sys.platform == 'darwin' and os.environ.get('EMBODIED_HL_MAC_COMPAT') == '1' and not hasattr(os,'memfd_create'):
 import tempfile
 import mujoco
 _paths={}
 _native=mujoco.mj_saveLastXML
 def _fd(name,flags=0):
  fd,path=tempfile.mkstemp(prefix='embodied-xml-',suffix='.xml')
  _paths[fd]=path
  return fd
 def _save(path,model,*args,**kwargs):
  s=os.fspath(path);prefix='/proc/self/fd/'
  if isinstance(s,str) and s.startswith(prefix) and s[len(prefix):].isdigit():
   dest=_paths.pop(int(s[len(prefix):]),None)
   if dest is not None:
    try:return _native(dest,model,*args,**kwargs)
    finally:
     try:os.unlink(dest)
     except FileNotFoundError:pass
  return _native(path,model,*args,**kwargs)
 os.memfd_create=_fd
 mujoco.mj_saveLastXML=_save
