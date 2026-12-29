# Test only, installed beside dwin_display by boot.py: at klippy:ready, read
# from the engine's real objects everything the screen reads, and look up every
# G-code command it can send.
import logging

from .dwin_display import actions, info, menu, screens, state
from .dwin_display.screen import Screen

MENUS = (
    menu.FILES, menu.PREPARE, menu.MOVE, menu.TUNE, menu.QUICK, menu.LEVEL, menu.CONTROL,
    menu.TEMP, menu.BEDPID, menu.ADV,
)


class DwinCheck:
    def __init__(self, config):
        self.printer = config.get_printer()
        self.printer.register_event_handler("klippy:ready", self._on_ready)

    def _on_ready(self):
        # An exception would leave klippy to report it in its own way: say it
        # here, where boot.py looks.
        try:
            self._check()
        except Exception:
            logging.exception("dwin_check: failed")
        else:
            logging.info("dwin_check: ok")

    def _check(self):
        eventtime = self.printer.get_reactor().monotonic()
        display = self.printer.lookup_object("dwin_display")
        sdcard = self.printer.lookup_object("virtual_sdcard")
        snap = state.read(self.printer, eventtime, state.LastM73())
        limits = state.limits(self.printer, eventtime)
        info.lines(self.printer, display.mcu, eventtime)

        model = menu.Ui(None)
        screens.draw_page(Screen(), menu.MAIN, screens.view(menu.MAIN, snap, model))
        model.reset(menu.PRINT)
        screens.draw_page(Screen(), menu.PRINT, screens.view(menu.PRINT, snap, model))

        # The tramming and MPC menus exist only where their entry does.
        names = MENUS + ((menu.TRAMMING,) if limits["tram"] else ())
        names += (menu.MPC,) if limits["mpc"] else ()
        for name in names:
            built = screens.build_menu(
                name, limits, lambda: sdcard.get_file_list(check_subdirs=True))
            for item in built.items:
                if item.key:
                    model.value_of(item.key, snap)

        self._check_commands(limits)
        logging.info("dwin_check: save restarts: %s", display._ui.save_restarts)
        logging.info(
            "dwin_check: probe menus: tramming %s, mesh %s; mpc %s",
            bool(limits["tram"]), limits["mesh"], limits["mpc"])

    def _check_commands(self, limits):
        names = ("pause", "resume", "cancel", "home", "motors_off", "cooldown", "restart",
                 "save_config")
        effects = [menu.Effect(name) for name in names]
        effects += [
            menu.Effect("print", "a.gcode"), menu.Effect("speed", 100),
            menu.Effect("flow", 100), menu.Effect("hotend", 0), menu.Effect("bed", 0),
            menu.Effect("fan", 50), menu.Effect("fan", 0), menu.Effect("babystep", 0.01),
            menu.Effect("move_x", 1.0), menu.Effect("move_e", 1.0),
            menu.Effect("save_setting", ("sound", True)), menu.Effect("autotune_bed", 60),
        ]
        if limits["mesh"]:
            effects += [menu.Effect("mesh"), menu.Effect("save_mesh")]
        if limits["tram"]:
            effects += [menu.Effect("tram"), menu.Effect("tram_move", limits["tram"][0])]
        if limits["mesh"] or limits["tram"]:
            effects.append(menu.Effect("mesh_load"))
        if limits["mpc_tune"]:
            effects.append(menu.Effect("autotune_mpc"))

        dock = self.printer.lookup_object("dockable_probe", None) is not None
        scripts = [actions.script(effect, homed=False, dock=dock) for effect in effects]
        scripts.append(actions.raise_z_script(0.0, 0.0, 250.0))
        known = self.printer.lookup_object("gcode").ready_gcode_handlers
        sent = {line.split()[0] for script in scripts for line in script.split("\n")}
        missing = sorted(sent - set(known))
        if missing:
            raise ValueError("no such G-code here: %s" % ", ".join(missing))


def load_config(config):
    return DwinCheck(config)
