//! Nebula's own registration of the two Almofala surveys, for the film.
//!
//! reels-engine <photo.octree> <slam.octree> <start.json> <out dir>
//! Writes registration.json, and photo.bin: every second photogrammetry point in the SLAM frame
//! (x y z minus the centre as f32, r g b and a zero byte).
use std::io::Write;
use std::path::Path;

use nebula_core::register::{refine, CloudInput, PairSolve, Params, Region, Setup, Similarity};
use nebula_core::{CancelToken, Descend, NodeData, Octree};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let args: Vec<String> = std::env::args().collect();
    let (photo, slam) = (Octree::open(Path::new(&args[1]))?, Octree::open(Path::new(&args[2]))?);
    let start: serde_json::Value = serde_json::from_str(&std::fs::read_to_string(&args[3])?)?;
    let out = Path::new(&args[4]);
    let origin: [f64; 3] = serde_json::from_value(start["origin"].clone())?;
    let centre: [f64; 3] = serde_json::from_value(start["centre"].clone())?;
    let transform: Similarity = serde_json::from_value(start["transform"].clone())?;
    let place = |o: [f64; 3]| Similarity { translation: o, ..Similarity::IDENTITY };
    let offset = photo.metadata().offset;
    let photo_place = place(std::array::from_fn(|a| offset[a] - origin[a]));
    let slam_world = place(slam.metadata().offset).matrix();
    let all = |_: &str, data: &NodeData| vec![true; data.len()];
    let cancel = CancelToken::default();

    let setup = Setup {
        region: Region::default(),
        pairs: vec![],
        start: PairSolve { transform, errors: vec![], rmse: 0.0, flagged: vec![], implied_tilt_deg: 0.0, implied_scale: transform.scale },
        params: Params { auto: true, estimate_scale: true, keep_vertical: false, scale_bound: 0.05, sample: 1_000_000, ..Params::default() },
    };
    let (fit, _) = refine(
        &CloudInput { octree: &photo, local_to_world: photo_place.matrix(), eligible: &all },
        &CloudInput { octree: &slam, local_to_world: slam_world, eligible: &all },
        &setup,
        &cancel,
        &|_| {},
    )?;
    let last = fit.passes.iter().rfind(|p| p.kept);
    println!("start scale {:.5}, refined {:.5}, offered {:?}", transform.scale, fit.refined.scale, fit.offered);
    println!("last pass {last:?}\nwarnings {:?}", fit.warnings);
    let summary = serde_json::json!({ "transform": fit.refined, "origin": origin, "scale": fit.scale, "passes": fit.passes, "warnings": fit.warnings });
    std::fs::write(out.join("registration.json"), serde_json::to_string_pretty(&summary)?)?;

    let world = photo_place.then(&fit.refined);
    let mut nodes = vec![];
    photo.traverse(|n| {
        nodes.push(n.id);
        Descend::Yes
    });
    let mut file = std::io::BufWriter::new(std::fs::File::create(out.join("photo.bin"))?);
    let mut n = 0u64;
    for id in nodes {
        let data = photo.read_node(id)?;
        let rgb = data.rgb.as_ref().ok_or("no colour")?;
        for (i, p) in data.positions.iter().enumerate() {
            n += 1;
            if n % 2 == 0 {
                continue;
            }
            let w = world.apply(p.map(f64::from));
            for a in 0..3 {
                file.write_all(&((w[a] - centre[a]) as f32).to_le_bytes())?;
            }
            file.write_all(&[(rgb[i][0] >> 8) as u8, (rgb[i][1] >> 8) as u8, (rgb[i][2] >> 8) as u8, 0])?;
        }
    }
    Ok(())
}
