# VisiData introspection notes

## Features auto-import

Everything under `visidata/features/` is auto-imported at startup. A feature
module (e.g. `command_server.py`) being present means its options and hooks are
already registered — don't add manual `import visidata.features.X` or assume a
flag is inert because the module "isn't wired up".

## Checking whether an option exists

`vd --help` omits plugin-registered options (e.g. `server_port` from
`command_server`), so absence there proves nothing. Check the option directly:

```sh
vd python3 -c 'from visidata import vd; print(vd.options.server_port)'
```

A value (even the default `0`) means the option is registered and the feature
loaded. The command server's listener binds in its `@VisiData.before mainloop`
hook, so it only starts in an interactive curses session — never in `--batch`.

## Checking the server port inside a cbox

`ss`/`netstat` aren't in the cbox base image, so `ss -ltn | grep PORT` returns
nothing and looks like "not bound" even when it is. Check via `/proc/net/tcp`
(port is hex, big-endian: 8123 = `1FBB`) or a python connect:

```sh
podman exec cbox-NAME sh -c 'grep -i ":1FBB" /proc/net/tcp'   # 0A = LISTEN
podman exec cbox-NAME python3 -c 'import socket; socket.create_connection(("127.0.0.1",8123),2)'
```
