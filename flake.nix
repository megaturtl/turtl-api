{
  description = "Python environment for turtl-api (my personal api to centralise a bunch of info I might want)";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs = {
    self,
    nixpkgs,
  }: let
    systems = ["x86_64-linux" "aarch64-linux" "x86_64-darwin" "aarch64-darwin"];
    forAllSystems = f: nixpkgs.lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});
    pythonDeps = ps: [ps.pytest];
  in {
    # `nix develop` (or direnv `use flake`) for live editing. The local source
    # is put on PYTHONPATH so edits take effect immediately, and `pytest` is on PATH.
    devShells = forAllSystems (pkgs: {
      default = pkgs.mkShell {
        packages = [
          (pkgs.python3.withPackages pythonDeps)
          pkgs.ruff
          pkgs.ty
        ];
      };
    });
  };
}
