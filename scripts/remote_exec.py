#!/usr/bin/env python
"""Small SSH/SFTP helper for the configured PGSVC server.

This script intentionally does not store passwords. Use --password-env to read
from an environment variable, or omit it to prompt securely.
"""

import argparse
import getpass
import os
import sys


HOST = "172.31.205.215"
PORT = 30310
USER = "root"


def _password(args):
    if args.password_env:
        value = os.environ.get(args.password_env)
        if value:
            return value
    return getpass.getpass(f"Password for {USER}@{HOST}:{PORT}: ")


def _client(args):
    try:
        import paramiko
    except ImportError as exc:
        raise SystemExit("paramiko is required: python -m pip install paramiko") from exc

    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(
        HOST,
        port=PORT,
        username=USER,
        password=_password(args),
        timeout=20,
        banner_timeout=20,
        auth_timeout=20,
    )
    return client


def cmd_exec(args):
    client = _client(args)
    try:
        stdin, stdout, stderr = client.exec_command(args.command, get_pty=args.pty, timeout=args.timeout)
        out = stdout.read().decode("utf-8", "replace")
        err = stderr.read().decode("utf-8", "replace")
        code = stdout.channel.recv_exit_status()
        if out:
            sys.stdout.write(out)
        if err:
            sys.stderr.write(err)
        return code
    finally:
        client.close()


def cmd_put(args):
    client = _client(args)
    try:
        sftp = client.open_sftp()
        try:
            sftp.put(args.local, args.remote)
        finally:
            sftp.close()
        print(f"uploaded {args.local} -> {args.remote}")
        return 0
    finally:
        client.close()


def cmd_get(args):
    client = _client(args)
    try:
        sftp = client.open_sftp()
        try:
            sftp.get(args.remote, args.local)
        finally:
            sftp.close()
        print(f"downloaded {args.remote} -> {args.local}")
        return 0
    finally:
        client.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description="SSH/SFTP helper for the configured PGSVC server.")
    parser.add_argument("--password-env", default=None, help="Environment variable containing the SSH password")
    sub = parser.add_subparsers(dest="command_name", required=True)

    p_exec = sub.add_parser("exec", help="Run a remote shell command")
    p_exec.add_argument("command")
    p_exec.add_argument("--timeout", type=int, default=None)
    p_exec.add_argument("--pty", action="store_true")
    p_exec.set_defaults(func=cmd_exec)

    p_put = sub.add_parser("put", help="Upload a file by SFTP")
    p_put.add_argument("--local", required=True)
    p_put.add_argument("--remote", required=True)
    p_put.set_defaults(func=cmd_put)

    p_get = sub.add_parser("get", help="Download a file by SFTP")
    p_get.add_argument("--remote", required=True)
    p_get.add_argument("--local", required=True)
    p_get.set_defaults(func=cmd_get)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
