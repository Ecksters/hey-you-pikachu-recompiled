/* Test-only input shim for the Python frontend. All player inputs are scripted.
 * Port 4 is either a raw Joybus bridge or the core's own VRU with a test input.
 */
#include "m64p_plugin.h"
#include <stdint.h>
#define API __declspec(dllexport)
typedef int (*callback)(int, unsigned char *);
static callback event;
static int raw;

API void Connect(callback cb, int use_raw) {
  event = cb;
  raw = use_raw;
}
API int PluginGetVersion(int *type, int *version, int *api, const char **name,
                         int *caps) {
  if (type)
    *type = 4;
  if (version)
    *version = 0x010000;
  if (api)
    *api = 0x020101;
  if (name)
    *name = "NPGE port 4 laboratory";
  if (caps)
    *caps = 0;
  return 0;
}
API void InitiateControllers(CONTROL_INFO info) {
  info.Controls[0] = (CONTROL){1, 0, PLUGIN_NONE, CONT_TYPE_STANDARD};
  info.Controls[1] = info.Controls[2] =
      (CONTROL){0, 0, PLUGIN_NONE, CONT_TYPE_STANDARD};
  info.Controls[3] =
      (CONTROL){1, raw, raw ? PLUGIN_RAW : PLUGIN_NONE, CONT_TYPE_VRU};
}
API int RomOpen(void) { return 1; }
API void RomClosed(void) {}
API void SDL_KeyDown(int mod, int key) {}
API void SDL_KeyUp(int mod, int key) {}
API void ControllerCommand(int i, unsigned char *p) {}
API void ReadController(int i, unsigned char *p) {
  if (i == 3 && p && raw && !event(4, p))
    p[1] |= 0x80;
}
API void GetKeys(int i, BUTTONS *b) {
  b->Value = (i == 0 || i == 3) ? event(i, 0) : 0;
}
API void SetMicState(int state) { event(5 + !!state, 0); }
API void ClearVRUWords(uint8_t n) { event(7, &n); }
API void SendVRUWord(uint16_t n, uint16_t *w, uint8_t lang) { event(8, 0); }
API void SetVRUWordMask(uint8_t n, uint8_t *mask) { event(9, 0); }
API void ReadVRUResults(uint16_t *err, uint16_t *count, uint16_t *mic,
                        uint16_t *level, uint16_t *duration,
                        uint16_t *matches) {
  /* The frontend may supply an earlier result instead of the synthetic success.
   */
  uint16_t reply[15] = {0, 1, 1000, 1000, 800, 0, 256};
  event(10, (unsigned char *)reply);
  *err = reply[0];
  *count = reply[1];
  *mic = reply[2];
  *level = reply[3];
  *duration = reply[4];
  for (int i = 0; i < 10; ++i)
    matches[i] = reply[i + 5];
}
