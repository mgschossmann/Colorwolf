from argparse import ArgumentParser

from common import settings
from common.model import drivers


def create_argument_parser():
    parser = ArgumentParser()

    parser.add_argument("pipeline",
        nargs="?",
        default=None,
        help="Filepath of initial pipeline to load"
    )

    parser.add_argument("--headless",
        dest="headless",
        action="store_true",
        default=False,
        help="Do not start the graphical editor"
    )

    parser.add_argument("--frequency",
        dest="execution_frequency",
        type=float,
        default=settings.execution_frequency,
        help="Rate at which values are updated"
    )

    backend_group = parser.add_mutually_exclusive_group()

    backend_group.add_argument("--backend-python",
        dest="backend_python",
        action="store_true",
        default=False,
        help="Use the Python backend"
    )

    backend_group.add_argument("--backend-nsvm",
        dest="backend_nsvm",
        action="store_true",
        default=False,
        help="Use the NSVM backend"
    )


    parser.add_argument("--osc-in",
        dest="osc_in",
        action="store_true",
        default=drivers.OscInputDriver.default_settings["enabled"],
        help="Enable OSC input"
    )

    parser.add_argument("--osc-in-host",
        dest="osc_in_host",
        default=drivers.OscInputDriver.default_settings["host"],
        help="Host to receive OSC messages from"
    )

    parser.add_argument("--osc-in-port",
        dest="osc_in_port",
        type=int,
        default=drivers.OscInputDriver.default_settings["port"],
        help="Port to receive OSC messages from"
    )


    parser.add_argument("--vumeter",
        dest="vumeter",
        action="store_true",
        default=drivers.VumeterInputDriver.default_settings["enabled"],
        help="Enable VUMeter via Jack"
    )

    parser.add_argument("--vumeter-path",
        dest="vumeter_path",
        default=drivers.VumeterInputDriver.default_settings["path"],
        help="Enable VUMeter via Jack. Argument: OSC path of the variable that is used as VUMeter input"
    )

    parser.add_argument("--vumeter-channels",
        dest="vumeter_channels",
        type=int,
        default=drivers.VumeterInputDriver.default_settings["num_channels"],
        help="Number of Jack ports to monitor levels of"
    )

    parser.add_argument("--vumeter-softness",
        dest="vumeter_softness",
        type=float,
        default=drivers.VumeterInputDriver.default_settings["softness"],
        help="Softness of the VU-Meter"
    )


    parser.add_argument("--artnet-in",
        dest="artnet_in",
        action="store_true",
        default=drivers.ArtnetInputDriver.default_settings["enabled"],
        help="Enable DMX input via Art-Net"
    )

    parser.add_argument("--artnet-in-path-prefix",
        dest="artnet_in_path_prefix",
        default=drivers.ArtnetInputDriver.default_settings["path_prefix"],
        help="Input path prefix of the variables that receive ArtNet universes. The path will be prefix + \"/\" + universe number"
    )

    parser.add_argument("--artnet-in-host",
        dest="artnet_in_host",
        default=drivers.ArtnetInputDriver.default_settings["host"],
        help="ArtNet input network interface hostname or IPv4 address (IPv6 if --artnet-ipv6 is passed)"
    )

    parser.add_argument("--artnet-in-port",
        dest="artnet_in_port",
        type=int,
        default=drivers.ArtnetInputDriver.default_settings["port"],
        help="ArtNet input port"
    )

    parser.add_argument("--artnet-in-universe",
        dest="artnet_in_universes",
        type=int,
        action="append",
        default=list(drivers.ArtnetInputDriver.default_settings["universes"]),
        help="ArtNet input universe numbers"
    )

    parser.add_argument("--artnet-in-ipv6",
        dest="artnet_in_ipv6",
        action="store_true",
        default=drivers.ArtnetInputDriver.default_settings["use_ipv6"],
        help="Use IPv6 instead of IPv4 for ArtNet output"
    )


    parser.add_argument("--osc-out",
        dest="osc_out",
        action="store_true",
        default=drivers.OscOutputDriver.default_settings["enabled"],
        help="Enable OSC output"
    )

    parser.add_argument("--osc-out-host",
        dest="osc_out_host",
        default=drivers.OscOutputDriver.default_settings["host"],
        help="Host to send OSC messages to"
    )

    parser.add_argument("--osc-out-port",
        dest="osc_out_port",
        type=int,
        default=drivers.OscOutputDriver.default_settings["port"],
        help="Host to send OSC messages to"
    )


    parser.add_argument("--dmx",
        dest="dmx",
        action="store_true",
        default=drivers.FtdiDmxOutputDriver.default_settings["enabled"],
        help="Enable DMX output via FTDI232RL-based interfaces"
    )

    parser.add_argument("--dmx-path",
        dest="dmx_path",
        default=drivers.FtdiDmxOutputDriver.default_settings["path"],
        help="Input path of the variable that is used as DMX output"
    )

    for nr, nrd in [("", "1"), *[(str(i), str(i)) for i in range(1, settings.num_artnet_universes+1)]]:

        parser.add_argument(f"--artnet{nr}",
            dest=f"artnet{nrd}",
            action="store_true",
            default=drivers.ArtnetOutputDriver.default_settings["enabled"],
            help="Enable DMX output via Art-Net"
        )

        parser.add_argument(f"--artnet{nr}-path",
            dest=f"artnet{nrd}_path",
            default=drivers.ArtnetOutputDriver.default_settings["path"],
            help="Output path of the variable that is used as ArtNet output"
        )

        parser.add_argument(f"--artnet{nr}-host",
            dest=f"artnet{nrd}_host",
            default=drivers.ArtnetOutputDriver.default_settings["host"],
            help="ArtNet destination hostname or IPv4 address (IPv6 if --artnet-ipv6 is passed)"
        )

        parser.add_argument(f"--artnet{nr}-port",
            dest=f"artnet{nrd}_port",
            type=int,
            default=drivers.ArtnetOutputDriver.default_settings["port"],
            help="ArtNet destination port"
        )

        parser.add_argument(f"--artnet{nr}-universe",
            dest=f"artnet{nrd}_universe",
            type=int,
            default=drivers.ArtnetOutputDriver.default_settings["artnet_universe"],
            help="ArtNet destination universe number"
        )

        parser.add_argument(f"--artnet{nr}-ipv6",
            dest=f"artnet{nrd}_ipv6",
            action="store_true",
            default=drivers.ArtnetOutputDriver.default_settings["use_ipv6"],
            help="Use IPv6 instead of IPv4 for ArtNet output"
        )

        parser.add_argument(f"--artnet{nr}-broadcast",
            dest=f"artnet{nrd}_broadcast",
            action="store_true",
            default=drivers.ArtnetOutputDriver.default_settings["use_broadcast"],
            help="Allow the ArtNet output to send to a broadcast address"
        )

    return parser


def initialize_settings(parsed_arguments):
    initial_settings = {}

    initial_settings["osc_input_settings"] = {
        "enabled":          parsed_arguments.osc_in,
        "host":             parsed_arguments.osc_in_host,
        "port":             parsed_arguments.osc_in_port
    }

    initial_settings["vumeter_input_settings"] = {
        "enabled":          parsed_arguments.vumeter,
        "path":             parsed_arguments.vumeter_path,
        "num_channels":     parsed_arguments.vumeter_channels,
        "softness":         parsed_arguments.vumeter_softness
    }

    initial_settings["artnet_input_settings"] = {
        "enabled":          parsed_arguments.artnet_in,
        "path_prefix":      parsed_arguments.artnet_in_path_prefix,
        "host":             parsed_arguments.artnet_in_host,
        "port":             parsed_arguments.artnet_in_port,
        "universes":        set(parsed_arguments.artnet_in_universes),
        "use_ipv6":         parsed_arguments.artnet_in_ipv6,
    }

    initial_settings["osc_output_settings"] = {
        "enabled":          parsed_arguments.osc_out,
        "host":             parsed_arguments.osc_out_host,
        "port":             parsed_arguments.osc_out_port
    }

    initial_settings["ftdi_dmx_output_settings"] = {
        "enabled":          parsed_arguments.dmx,
        "path":             parsed_arguments.dmx_path
    }

    initial_settings["artnet_output_settings"] = [{
        "enabled":          getattr(parsed_arguments, f"artnet{i}"),
        "path":             getattr(parsed_arguments, f"artnet{i}_path"),
        "host":             getattr(parsed_arguments, f"artnet{i}_host"),
        "port":             getattr(parsed_arguments, f"artnet{i}_port"),
        "artnet_universe":  getattr(parsed_arguments, f"artnet{i}_universe"),
        "use_ipv6":         getattr(parsed_arguments, f"artnet{i}_ipv6"),
        "use_broadcast":    getattr(parsed_arguments, f"artnet{i}_broadcast"),
    } for i in range(1, settings.num_artnet_universes+1)]

    return initial_settings