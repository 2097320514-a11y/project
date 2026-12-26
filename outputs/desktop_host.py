"""Local backend owned by the desktop process. EOF also handles an unexpected exit."""
import sys,threading
from dm import ThreadingHTTPServer,Handler,shutdown
class Private(ThreadingHTTPServer):
    allow_reuse_address=False
    daemon_threads=True
def main():
    with Private(("127.0.0.1",18628),Handler) as server:
        def wait_for_exit():
            sys.stdin.buffer.read(1)
            server.shutdown()
        threading.Thread(target=wait_for_exit,daemon=True).start()
        try:
            server.serve_forever(poll_interval=.2)
        finally:
            shutdown()
if __name__=="__main__":
    main()
