import tcod

def main() -> None:
    # Setup the TCOD window
    tileset = tcod.tileset.load_tilesheet(
        "https://raw.githubusercontent.com/libtcod/python-tcod/master/examples/fonts/dejavu10x10_gs_tc.png",
        32,
        8,
        tcod.tileset.CHARMAP_TCOD,
    )
    
    with tcod.context.new_terminal(
        80,
        50,
        tileset=tileset,
        title="Golf Range Management Sim",
        vsync=True,
    ) as context:
        root_console = tcod.console.Console(80, 50)
        
        while True:
            root_console.clear()
            root_console.print(x=1, y=1, string="Golf Range Sim Initialized")
            context.present(root_console)
            
            for event in tcod.event.wait():
                if isinstance(event, tcod.event.Quit):
                    raise SystemExit()
                elif isinstance(event, tcod.event.KeyDown):
                    if event.sym == tcod.event.KeySym.ESCAPE:
                        raise SystemExit()

if __name__ == "__main__":
    main()
