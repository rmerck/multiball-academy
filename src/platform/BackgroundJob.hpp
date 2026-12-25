#pragma once

#include <SDL3/SDL.h>

#include <atomic>
#include <functional>
#include <utility>

namespace pinball {

// One piece of work on a thread of its own. What it writes belongs to it
// until done() is true, and to the thread that made the job after that.
// Destroying the job asks it to stop and waits for it.
class BackgroundJob {
 public:
  using Work = std::function<void(const std::atomic<bool>& cancelled)>;

  // Where no thread can be had the work is done at once, here.
  explicit BackgroundJob(Work work) : work_(std::move(work)) {
    const SDL_PropertiesID props = SDL_CreateProperties();
    SDL_SetPointerProperty(props, SDL_PROP_THREAD_CREATE_ENTRY_FUNCTION_POINTER,
                           reinterpret_cast<void*>(&BackgroundJob::run));
    SDL_SetPointerProperty(props, SDL_PROP_THREAD_CREATE_USERDATA_POINTER, this);
    SDL_SetStringProperty(props, SDL_PROP_THREAD_CREATE_NAME_STRING, "load");
    // A new thread's own stack is small on the Mac and iOS.
    SDL_SetNumberProperty(props, SDL_PROP_THREAD_CREATE_STACKSIZE_NUMBER, 4 * 1024 * 1024);
    thread_ = SDL_CreateThreadWithProperties(props);
    SDL_DestroyProperties(props);
    if (thread_ == nullptr) {
      (void)run(this);
    }
  }
  ~BackgroundJob() {
    cancelled_.store(true, std::memory_order_relaxed);
    SDL_WaitThread(thread_, nullptr);  // Nothing for a null thread.
  }
  BackgroundJob(const BackgroundJob&) = delete;
  BackgroundJob& operator=(const BackgroundJob&) = delete;

  [[nodiscard]] bool done() const noexcept { return done_.load(std::memory_order_acquire); }

 private:
  static int SDLCALL run(void* self) {
    auto* const job = static_cast<BackgroundJob*>(self);
    job->work_(job->cancelled_);
    job->done_.store(true, std::memory_order_release);
    return 0;
  }

  Work work_;
  std::atomic<bool> cancelled_{false};
  std::atomic<bool> done_{false};
  SDL_Thread* thread_ = nullptr;
};

}  // namespace pinball
