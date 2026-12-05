import psutil


class ProcessMonitor:

    def get_running_processes(self):

        processes = []

        for process in psutil.process_iter(
            ["pid", "name", "cpu_percent", "memory_percent"]
        ):

            try:

                info = process.info

                processes.append({
                    "pid": info["pid"],
                    "name": info["name"],
                    "cpu": info["cpu_percent"],
                    "memory": info["memory_percent"]
                })

            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        return processes