{pkgs}: let
  pythonPackages = import ./python-packages.nix;
  pythonEnv = pkgs.python3.withPackages pythonPackages;
in
  pkgs.stdenvNoCC.mkDerivation {
    pname = "turtl-api";
    version = "0.1.0";
    src = ./.;

    nativeBuildInputs = [pkgs.makeWrapper];

    installPhase = ''
      mkdir -p $out/share/turtl-api $out/bin
      cp -r . $out/share/turtl-api

      makeWrapper ${pythonEnv}/bin/uvicorn $out/bin/turtl-api \
        --set PYTHONPATH "$out/share/turtl-api" \
        --add-flags "src.main:app"
    '';
  }
