class ProcessAnalyser:

    def analyse_processes(self, processes):

        results = []

        for process in processes:

            suspicious = False
            reason = "Normal process activity"

            if process.get("cpu") is not None:

                if process["cpu"] > 90:

                    suspicious = True
                    reason = "High CPU usage"

            if process.get("memory") is not None:

                if process["memory"] > 80:

                    suspicious = True
                    reason = "High memory usage"

            results.append({
                "pid": process["pid"],
                "name": process["name"],
                "suspicious": suspicious,
                "reason": reason
            })

        return results