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

    host = lib.mkOption {
      type = lib.types.str;
      default = "127.0.0.1";
      description = "Address on which Turtl API listens. The loopback default limits access to local processes.";
    };

    port = lib.mkOption {
      type = lib.types.port;
      default = 8000;
    };

    umamiBaseUrl = lib.mkOption {
      type = lib.types.str;
      example = "http://127.0.0.1:3010/api/";
      description = "Base URL for the Umami API, including /api/. Sets UMAMI_BASE_URL.";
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

      environment.UMAMI_BASE_URL = cfg.umamiBaseUrl;
      serviceConfig =
        {
          ExecStart = "${cfg.package}/bin/turtl-api --host ${lib.escapeShellArg cfg.host} --port ${toString cfg.port}";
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
