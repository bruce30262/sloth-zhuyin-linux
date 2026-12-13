#pragma once

#include <cstdlib>
#include <filesystem>
#include <string>
#include <unistd.h>

// StatusNotifierItem consumers run outside the sandbox. Flatpak exposes this
// per-app runtime directory at the same path to the host and the application.
class SlothTrayIcon {
public:
    SlothTrayIcon() {
        const char *runtime = std::getenv("XDG_RUNTIME_DIR");
        if (!runtime || runtime[0] != '/')
            return;
        std::string dir = std::string(runtime) + "/app/org.fcitx.Fcitx5/sloth-XXXXXX";
        if (!mkdtemp(dir.data()))
            return;
        dir_ = dir;
        const auto file = dir + "/fcitx-sloth.png";
        std::error_code error;
        if (std::filesystem::copy_file(
                "/app/addons/Sloth/share/icons/hicolor/48x48/apps/fcitx-sloth.png",
                file, error))
            path_ = file;
    }

    ~SlothTrayIcon() {
        if (!path_.empty())
            unlink(path_.c_str());
        if (!dir_.empty())
            rmdir(dir_.c_str());
    }

    SlothTrayIcon(const SlothTrayIcon &) = delete;
    SlothTrayIcon &operator=(const SlothTrayIcon &) = delete;
    const std::string &path() const { return path_; }

private:
    std::string dir_;
    std::string path_;
};
