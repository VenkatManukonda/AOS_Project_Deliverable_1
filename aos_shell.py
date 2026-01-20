import os
import sys
import subprocess
import signal
import shlex

jobs = {}
job_counter = 1

def signal_handler(signum, frame):
    print("\nType 'exit' to quit.")
signal.signal(signal.SIGINT, signal_handler)

def run_builtin(command, args, redirect_out=None):
    global jobs, job_counter

    if command == "cd":
        if len(args) == 0:
            print("cd: missing argument")
            return True
        try:
            os.chdir(args[0])
        except Exception as e:
            print(f"cd: {e}")

    elif command == "pwd":
        print(os.getcwd())

    elif command == "exit":
        sys.exit(0)

    elif command == "echo":
        output = " ".join(args)
        if redirect_out:
            with open(redirect_out, "w") as f:
                f.write(output + "\n")
        else:
            print(output)

    elif command == "clear":
        os.system("clear")

    elif command == "ls":
        try:
            files = os.listdir(os.getcwd())
            print("\n".join(files))
        except Exception as e:
            print(f"ls: {e}")

    elif command == "cat":
        if len(args) == 0:
            print("cat: missing filename")
            return True
        try:
            with open(args[0], 'r') as file:
                print(file.read())
        except Exception as e:
            print(f"cat: {e}")

    elif command == "mkdir":
        if len(args) == 0:
            print("mkdir: missing directory")
            return True
        try:
            os.mkdir(args[0])
        except Exception as e:
            print(f"mkdir: {e}")

    elif command == "rmdir":
        if len(args) == 0:
            print("rmdir: missing directory")
            return True
        try:
            os.rmdir(args[0])
        except Exception as e:
            print(f"rmdir: {e}")

    elif command == "rm":
        if len(args) == 0:
            print("rm: missing filename")
            return True
        try:
            os.remove(args[0])
        except Exception as e:
            print(f"rm: {e}")

    elif command == "touch":
        if len(args) == 0:
            print("touch: missing filename")
            return True
        try:
            with open(args[0], 'a'):
                os.utime(args[0], None)
        except Exception as e:
            print(f"touch: {e}")

    elif command == "kill":
        if len(args) == 0:
            print("kill: missing pid")
            return True
        try:
            os.kill(int(args[0]), signal.SIGTERM)
        except Exception as e:
            print(f"kill: {e}")

    elif command == "jobs":
        for jid, proc in jobs.items():
            status = "Running" if proc.poll() is None else "Done"
            print(f"[{jid}] {proc.pid} {status}")

    elif command == "fg":
        if len(args) == 0:
            print("fg: missing job id")
            return True
        jid = int(args[0])
        if jid not in jobs:
            print(f"fg: job {jid} not found")
            return True
        proc = jobs[jid]
        proc.wait()
        del jobs[jid]

    elif command == "bg":
        if len(args) == 0:
            print("bg: missing job id")
            return True
        jid = int(args[0])
        if jid not in jobs:
            print(f"bg: job {jid} not found")
            return True
        print(f"Resuming job [{jid}] in background")

    else:
        return False

    return True

def parse_redirection(tokens):
    if ">" in tokens:
        idx = tokens.index(">")
        return tokens[:idx], tokens[idx+1]
    return tokens, None

def main():
    global jobs, job_counter

    while True:
        try:
            line = input("aos-shell> ").strip()
            if not line:
                continue

            background = line.endswith("&")
            if background:
                line = line[:-1].strip()

            tokens = shlex.split(line)
            tokens, redirect_out = parse_redirection(tokens)

            if len(tokens) == 0:
                continue

            command = tokens[0]
            args = tokens[1:]

            if run_builtin(command, args, redirect_out):
                continue

            try:
                if background:
                    proc = subprocess.Popen(tokens)
                    jobs[job_counter] = proc
                    print(f"[{job_counter}] {proc.pid}")
                    job_counter += 1
                else:
                    if redirect_out:
                        with open(redirect_out, "w") as f:
                            subprocess.run(tokens, stdout=f)
                    else:
                        subprocess.run(tokens)
            except FileNotFoundError:
                print(f"{command}: command not found")
            except Exception as e:
                print(f"Error: {e}")

        except EOFError:
            print("\nExiting shell...")
            break

if __name__ == "__main__":
    main()
