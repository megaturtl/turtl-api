{
  description = "Development environment for turtl-api";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs = {
    nixpkgs,
    self,
    ...
  }: let
    lib = nixpkgs.lib;

    systems = [
      "x86_64-linux"
      "aarch64-linux"
      "x86_64-darwin"
      "aarch64-darwin"
    ];

    forEachSystem = lib.genAttrs systems;

    pythonPackages = import ./python-packages.nix;
  in {
    devShells = forEachSystem (system: let
      pkgs = nixpkgs.legacyPackages.${system};
    in {
      default = pkgs.mkShell {
        packages = [
          (pkgs.python3.withPackages pythonPackages)
          pkgs.ruff
          pkgs.ty
        ];

        shellHook = ''
          export PYTHONPATH="$PWD''${PYTHONPATH:+:$PYTHONPATH}"
        '';
      };
    });

    packages = forEachSystem (system: let
      pkgs = nixpkgs.legacyPackages.${system};
    in {
      default = pkgs.callPackage ./package.nix {};
      turtl-api = self.packages.${system}.default;
    });

    nixosModules.default = import ./module.nix;
  };
}
