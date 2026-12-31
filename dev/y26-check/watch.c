/* watch.c : twice a second: how large the graphics process of WebKit is (footprint: the memory that the system counts against a process), how much it works and how old it is; what the pages and the program hold; how much is free.
 * watch on-file hang.sh out-folder : while the on-file is there a show runs. A graphics process that worked and then does nothing at all for 2.5 s hangs: then hang.sh pid out-folder number asks the system what it waits for (three times at most) */
#include <libproc.h>
#include <mach/mach_time.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
#include <sys/sysctl.h>
#include <sys/time.h>
#include <sys/types.h>
#include <time.h>
#include <unistd.h>

int main(int argc, char **argv) {
  static pid_t pid[8192]; mach_timebase_info_data_t tb; mach_timebase_info(&tb); double sec = (double)tb.numer / tb.denom / 1e9, busy = 0, idle = 0, cpuWas = 0, tWas = 0; pid_t was = 0; int hangs = 0; setvbuf(stdout, NULL, _IOLBF, 0);
  for (;; usleep(500000)) {
    struct timeval t; gettimeofday(&t, NULL); time_t s = t.tv_sec; char at[32]; strftime(at, sizeof at, "%H:%M:%S", localtime(&s)); double now = t.tv_sec + t.tv_usec / 1e6;
    int n = proc_listallpids(pid, sizeof pid), pages = 0, videos = 0, found = 0; double all = 0, most = 0, ppt = 0, video = 0, cpu = 0; char gpu[256] = "GPU -";
    for (int i = 0; i < n; i++) {
      char name[64] = ""; if (pid[i] <= 0 || proc_name(pid[i], name, sizeof name) <= 0) continue;
      int g = strstr(name, "WebKit.GPU") != NULL, c = strstr(name, "WebKit.WebContent") != NULL, p = strstr(name, "Microsoft PowerP") != NULL, v = strstr(name, "VTDecoder") != NULL; if (!g && !c && !p && !v) continue;
      struct rusage_info_v4 r; memset(&r, 0, sizeof r); if (proc_pid_rusage(pid[i], RUSAGE_INFO_V4, (rusage_info_t *)&r) != 0) continue; double m = r.ri_phys_footprint / 1048576.0;
      if (g) { found = pid[i]; cpu = (double)(r.ri_user_time + r.ri_system_time) * sec; snprintf(gpu, sizeof gpu, "GPU %d footprint %.0f peak %.0f rss %.0f MB cpu %.2f age %.0f s", (int)pid[i], m, r.ri_lifetime_max_phys_footprint / 1048576.0, r.ri_resident_size / 1048576.0, cpu, (double)(mach_absolute_time() - r.ri_proc_start_abstime) * sec); }
      else if (c) { pages++; all += m; if (m > most) most = m; } else if (p) ppt = m; else { videos++; video += m; }
    }
    int level = -1; size_t z = sizeof level; sysctlbyname("kern.memorystatus_level", &level, &z, NULL, 0); struct xsw_usage x; memset(&x, 0, sizeof x); z = sizeof x; sysctlbyname("vm.swapusage", &x, &z, NULL, 0); double la[3] = {0, 0, 0}; getloadavg(la, 3);
    if (found != was) { printf("%s NEW GPU %d after %d\n", at, found, (int)was); was = found; cpuWas = cpu; tWas = now; busy = idle = 0; }
    double part = now > tWas ? (cpu - cpuWas) / (now - tWas) : 0; cpuWas = cpu; double step = now - tWas; tWas = now;
    printf("%s.%03d %s work %.0f%% | pages %d %.0f MB, largest %.0f | program %.0f | video %d %.0f | free %d%% swap %.0f load %.1f\n", at, (int)(t.tv_usec / 1000), gpu, part * 100, pages, all, most, ppt, videos, video, level, x.xsu_used / 1048576.0, la[0]);
    if (!found || argc < 4 || access(argv[1], F_OK) != 0) { idle = busy = 0; continue; }
    if (part > .03) { busy += step; idle = 0; } else if (part < .004) idle += step;
    if (busy > 3 && idle > 2.5 && hangs < 3) { char cmd[1024]; hangs++; printf("%s HANG %d: the graphics process does nothing\n", at, hangs); snprintf(cmd, sizeof cmd, "bash '%s' %d '%s' w%d >/dev/null 2>&1 &", argv[2], found, argv[3], hangs); if (system(cmd)) printf("cannot start hang.sh\n"); busy = idle = 0; }
  }
}
