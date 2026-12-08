// Ferramentas de imagem do próprio macOS (Apple Vision). Rodam no Mac, sem internet e sem instalar nada.
//
// Uso:
//   visao texto <imagem> [...]          uma linha JSON por imagem: cada linha de texto lida, com a caixa em pixels
//   visao marcos <imagem> [...]         uma linha JSON por imagem: rostos com caixa e marcos (olhos, boca...) em pixels
//   visao rostos <pasta> <saida.json>   rosto em cada quadro de uma pasta (caixas de 0 a 1, origem em cima), para vídeo
//   visao pessoa <entrada> <saida>      máscara da pessoa (PNG cinza). Entrada e saída podem ser arquivo ou pasta.
//
// Os scripts do kit compilam este arquivo sozinhos (swiftc -O visao.swift -o visao) e guardam o binário em
// ~/.cache/kit-vmb/bin. A imagem chega já endireitada pelo Python, então a orientação do EXIF não é lida aqui.
import Foundation
import Vision
import ImageIO
import CoreImage

func carregar(_ path: String) -> CGImage? {
  let url = URL(fileURLWithPath: path)
  guard let src = CGImageSourceCreateWithURL(url as CFURL, nil) else { return nil }
  return CGImageSourceCreateImageAtIndex(src, 0, nil)
}

func linhaJSON(_ obj: Any) {
  if let data = try? JSONSerialization.data(withJSONObject: obj), let s = String(data: data, encoding: .utf8) {
    print(s)
  }
}

func gravarJSON(_ obj: Any, _ path: String) throws {
  let data = try JSONSerialization.data(withJSONObject: obj, options: [.prettyPrinted, .sortedKeys])
  try data.write(to: URL(fileURLWithPath: path))
}

// Caixa do Vision (0 a 1, origem embaixo) -> pixels [x0, y0, x1, y1] com origem em cima.
func caixaPx(_ b: CGRect, _ w: Int, _ h: Int) -> [Double] {
  return [Double(b.minX) * Double(w), (1 - Double(b.maxY)) * Double(h),
          Double(b.maxX) * Double(w), (1 - Double(b.minY)) * Double(h)]
}

func texto(_ path: String) {
  let nome = URL(fileURLWithPath: path).lastPathComponent
  guard let img = carregar(path) else { linhaJSON(["arquivo": nome, "erro": "leitura"]); return }
  let w = img.width, h = img.height
  let req = VNRecognizeTextRequest()
  req.recognitionLevel = .accurate
  req.usesLanguageCorrection = false   // não "corrige" número nem nome: lê o que está lá
  req.minimumTextHeight = 0.0
  if let langs = try? req.supportedRecognitionLanguages(), langs.contains("pt-BR") {
    req.recognitionLanguages = ["pt-BR", "en-US"]
  }
  let handler = VNImageRequestHandler(cgImage: img, options: [:])
  do { try handler.perform([req]) } catch { linhaJSON(["arquivo": nome, "erro": "vision"]); return }
  var linhas: [[String: Any]] = []
  for o in req.results ?? [] {
    guard let c = o.topCandidates(1).first else { continue }
    linhas.append(["texto": c.string, "conf": Double(c.confidence), "caixa": caixaPx(o.boundingBox, w, h)])
  }
  linhaJSON(["arquivo": nome, "w": w, "h": h, "textos": linhas])
}

func pts(_ r: VNFaceLandmarkRegion2D?, _ w: Int, _ h: Int) -> [[Double]] {
  guard let r = r else { return [] }
  return r.pointsInImage(imageSize: CGSize(width: w, height: h)).map { [Double($0.x), Double(h) - Double($0.y)] }
}

func marcos(_ path: String) {
  let nome = URL(fileURLWithPath: path).lastPathComponent
  guard let img = carregar(path) else { linhaJSON(["arquivo": nome, "erro": "leitura"]); return }
  let w = img.width, h = img.height
  let req = VNDetectFaceLandmarksRequest()
  let handler = VNImageRequestHandler(cgImage: img, options: [:])
  var faces: [[String: Any]] = []
  do {
    try handler.perform([req])
    let qreq = VNDetectFaceCaptureQualityRequest()
    qreq.inputFaceObservations = req.results ?? []
    try? handler.perform([qreq])
    let qual = (qreq.results ?? []).map { Double($0.faceCaptureQuality ?? -1) }
    for (i, f) in (req.results ?? []).enumerated() {
      let bb = f.boundingBox
      // bbox no formato [x, y, largura, altura], em pixels, origem em cima
      var d: [String: Any] = [
        "bbox": [Double(bb.minX) * Double(w), Double(h) - Double(bb.maxY) * Double(h),
                 Double(bb.width) * Double(w), Double(bb.height) * Double(h)],
        "conf": Double(f.confidence),
        "qualidade": i < qual.count ? qual[i] : -1,
        "yaw": f.yaw?.doubleValue ?? 0,
      ]
      if let lm = f.landmarks {
        d["olho_esq"] = pts(lm.leftEye, w, h); d["olho_dir"] = pts(lm.rightEye, w, h)
        d["pupila_esq"] = pts(lm.leftPupil, w, h); d["pupila_dir"] = pts(lm.rightPupil, w, h)
        d["sobr_esq"] = pts(lm.leftEyebrow, w, h); d["sobr_dir"] = pts(lm.rightEyebrow, w, h)
        d["nariz"] = pts(lm.nose, w, h); d["labios"] = pts(lm.outerLips, w, h); d["boca"] = pts(lm.innerLips, w, h)
        d["contorno"] = pts(lm.faceContour, w, h)
      }
      faces.append(d)
    }
  } catch { linhaJSON(["arquivo": nome, "erro": "vision"]); return }
  linhaJSON(["arquivo": nome, "w": w, "h": h, "rostos": faces])
}

func imagensDaPasta(_ dir: String) throws -> [String] {
  return try FileManager.default.contentsOfDirectory(atPath: dir)
    .filter { $0.lowercased().hasSuffix(".jpg") || $0.lowercased().hasSuffix(".png") }.sorted()
}

func rostosPasta(_ dir: String, _ outPath: String) throws {
  var out: [[String: Any]] = []
  for f in try imagensDaPasta(dir) {
    let p = URL(fileURLWithPath: dir).appendingPathComponent(f).path
    guard let img = carregar(p) else { continue }
    let req = VNDetectFaceRectanglesRequest()
    let qual = VNDetectFaceCaptureQualityRequest()
    let h = VNImageRequestHandler(cgImage: img, options: [:])
    try? h.perform([req, qual])
    let qs = qual.results ?? []
    var faces: [[String: Any]] = []
    for (i, o) in (req.results ?? []).enumerated() {
      let b = o.boundingBox
      var d: [String: Any] = ["x": b.minX, "y": 1 - b.maxY, "w": b.width, "h": b.height, "conf": o.confidence]
      if i < qs.count, let q = qs[i].faceCaptureQuality { d["qualidade"] = q }
      faces.append(d)
    }
    out.append(["quadro": f, "largura": img.width, "altura": img.height, "rostos": faces])
  }
  try gravarJSON(out, outPath)
  print("rostos: \(out.count) quadros -> \(outPath)")
}

func mascara(_ entrada: String, _ saida: String, _ ctx: CIContext) throws -> Bool {
  let req = VNGeneratePersonSegmentationRequest()
  req.qualityLevel = .accurate
  req.outputPixelFormat = kCVPixelFormatType_OneComponent8
  let h = VNImageRequestHandler(url: URL(fileURLWithPath: entrada), options: [:])
  try h.perform([req])
  guard let pb = req.results?.first?.pixelBuffer else { return false }
  let ci = CIImage(cvPixelBuffer: pb)
  try ctx.writePNGRepresentation(of: ci, to: URL(fileURLWithPath: saida), format: .L8,
                                 colorSpace: CGColorSpaceCreateDeviceGray())
  return true
}

func pessoa(_ entrada: String, _ saida: String) throws {
  let ctx = CIContext()
  var ehPasta: ObjCBool = false
  FileManager.default.fileExists(atPath: entrada, isDirectory: &ehPasta)
  if !ehPasta.boolValue {
    print(try mascara(entrada, saida, ctx) ? "ok" : "sem pessoa")
    return
  }
  try FileManager.default.createDirectory(atPath: saida, withIntermediateDirectories: true)
  var n = 0
  for f in try imagensDaPasta(entrada) {
    let src = URL(fileURLWithPath: entrada).appendingPathComponent(f).path
    let dst = URL(fileURLWithPath: saida).appendingPathComponent((f as NSString).deletingPathExtension + ".png").path
    if try mascara(src, dst, ctx) { n += 1 }
  }
  print("pessoa: \(n) mascaras -> \(saida)")
}

let args = CommandLine.arguments
let precisa = ["rostos": 4, "pessoa": 4]
guard args.count >= 3, args.count >= (precisa[args[1]] ?? 3) else {
  print("uso: visao texto <img>... | visao marcos <img>... | visao rostos <pasta> <saida.json> | visao pessoa <entrada> <saida>")
  exit(2)
}
do {
  switch args[1] {
  case "texto": for p in args.dropFirst(2) { texto(p) }
  case "marcos": for p in args.dropFirst(2) { marcos(p) }
  case "rostos": try rostosPasta(args[2], args[3])
  case "pessoa": try pessoa(args[2], args[3])
  default: print("comando desconhecido: \(args[1])"); exit(2)
  }
} catch {
  print("ERRO: \(error)"); exit(1)
}
