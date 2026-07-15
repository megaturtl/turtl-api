{
  config,
  lib,
  pkgs,
  ...
}: let
  cfg = config.services.turtlApi;
in {
  options.services.turtlApi = {
    enable = lib.mkEnableOption "turtl-api service";

    package = lib.mkOption {
      type = lib.types.package;
      default = pkgs.callPackage ./package.nix {};
      description = "turtl-api package to run";
    };

    port = lib.mkOption {
      type = lib.types.port;
      default = 8000;
    };

    user = lib.mkOption {
      type = lib.types.str;
      default = "turtl-api";
    };

    environmentFile = lib.mkOption {
      type = lib.types.nullOr lib.types.path;
      default = null;
      description = "Path to an EnvironmentFile containing secrets for the service (supply using sops-nix on the host).";
    };
  };

  config = lib.mkIf cfg.enable {
    users.users.${cfg.user} = {
      isSystemUser = true;
      group = cfg.user;
    };
    users.groups.${cfg.user} = {};

    systemd.services.turtlApi = {
      description = "turtl-api service";
      wantedBy = ["multi-user.target"];
      after = ["network.target"];

      serviceConfig =
        {
          ExecStart = "${cfg.package}/bin/turtl-api --host 0.0.0.0 --port ${toString cfg.port}";
          User = cfg.user;
          Group = cfg.user;
          Restart = "on-failure";

          StateDirectory = "turtl-api";

          NoNewPrivileges = true;
          PrivateTmp = true;
          ProtectSystem = "strict";
          ProtectHome = true;
          ReadWritePaths = ["/var/lib/turtl-api"];
        }
        // lib.optionalAttrs (cfg.environmentFile != null) {
          EnvironmentFile = cfg.environmentFile;
        };
    };
  };
}
