// On-demand dependency of Sloth. Only the Fcitx event loop owns this child.
#include <fcitx/addonfactory.h>
#include <fcitx/addonmanager.h>
#include <fcitx/instance.h>
#include <fcitx-utils/event.h>
#include <algorithm>
#include <cerrno>
#include <csignal>
#include <cstdio>
#include <memory>
#include <sys/prctl.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <unistd.h>

#define ROOT "/app/addons/Sloth"
#define DATA ROOT "/share/sloth/"

namespace {
constexpr uint64_t second = 1000000;

class Decoder final : public fcitx::AddonInstance {
public:
    explicit Decoder(fcitx::EventLoop &loop) {
        timer_ = loop.addTimeEvent(
            CLOCK_MONOTONIC, fcitx::now(CLOCK_MONOTONIC) + second, 100000,
            [this](fcitx::EventSourceTime *timer, uint64_t) {
                uint64_t delay = second;
                if (!running()) {
                    // Limit retries if a broken installation cannot load models.
                    if (fcitx::now(CLOCK_MONOTONIC) - started_ >= 30 * second)
                        retry_ = second;
                    start();
                    delay = retry_;
                    retry_ = std::min(30 * second, retry_ * 2);
                }
                timer->setNextInterval(delay);
                timer->setOneShot();
                return true;
            });
        start();
    }

    ~Decoder() override {
        timer_.reset();
        if (!running())
            return;
        kill(pid_, SIGTERM);
        for (int i = 0; i < 20; ++i) {
            if (!running())
                return;
            usleep(10000);
        }
        if (running()) {
            kill(pid_, SIGKILL);
            while (waitpid(pid_, nullptr, 0) < 0 && errno == EINTR) {}
        }
    }

private:
    void start() {
        started_ = fcitx::now(CLOCK_MONOTONIC);
        const pid_t parent = getpid();
        pid_ = fork();
        if (pid_ < 0)
            perror("Sloth decoder fork");
        if (pid_ != 0)
            return;

        // Fcitx blocks signals for its event loop. Restore them in the child.
        sigset_t empty;
        sigemptyset(&empty);
        signal(SIGTERM, SIG_DFL);
        sigprocmask(SIG_SETMASK, &empty, nullptr);
        if (prctl(PR_SET_PDEATHSIG, SIGTERM) < 0 || getppid() != parent)
            _exit(1);
        umask(0077);
        execl(ROOT "/lib/sloth-ime/slothd_slothe", "slothd_slothe",
              "-m", DATA "models/slothe-t-12m-256x12.gguf",
              "-t", DATA "phonetic_table.tsv", "-v", DATA "syl_vocab.json",
              "-j", DATA "char2id.json",
              "-p", DATA "models/pred_q35_60m-q4.gguf", nullptr);
        _exit(127);
    }

    bool running() const {
        if (pid_ <= 0)
            return false;
        pid_t result;
        do {
            result = waitpid(pid_, nullptr, WNOHANG);
        } while (result < 0 && errno == EINTR);
        return result == 0;
    }

    std::unique_ptr<fcitx::EventSourceTime> timer_;
    uint64_t started_ = 0;
    uint64_t retry_ = second;
    pid_t pid_ = -1;
};

class DecoderFactory final : public fcitx::AddonFactory {
public:
    fcitx::AddonInstance *create(fcitx::AddonManager *manager) override {
        return new Decoder(manager->instance()->eventLoop());
    }
};
} // namespace
FCITX_ADDON_FACTORY(DecoderFactory)
