// Transcrição da fala em pt-BR com o reconhecedor do próprio macOS (SpeechTranscriber), no Mac, sem internet.
// Precisa do macOS 26 ou mais novo.
//
// Uso:
//   fala <audio.wav> <saida.json> [glossario.json]
// O glossário (campo "termos") lista nomes e siglas que o reconhecedor deve preferir.
// Os scripts do kit compilam este arquivo sozinhos (swiftc -O fala.swift -o fala).
import Foundation
import Speech
import AVFoundation

func gravarJSON(_ obj: Any, _ path: String) throws {
  let data = try JSONSerialization.data(withJSONObject: obj, options: [.prettyPrinted, .sortedKeys])
  try data.write(to: URL(fileURLWithPath: path))
}

@available(macOS 26.0, *)
func transcrever(_ audioPath: String, _ outPath: String, _ glossario: String?) async throws {
  let file = try AVAudioFile(forReading: URL(fileURLWithPath: audioPath))
  let t = SpeechTranscriber(locale: Locale(identifier: "pt-BR"),
                            transcriptionOptions: [],
                            reportingOptions: [],
                            attributeOptions: [.audioTimeRange, .transcriptionConfidence])
  let analyzer = SpeechAnalyzer(modules: [t])
  if let g = glossario, let d = try? Data(contentsOf: URL(fileURLWithPath: g)),
     let obj = try? JSONSerialization.jsonObject(with: d) as? [String: Any],
     let termos = obj["termos"] as? [String], !termos.isEmpty {
    let ctx = AnalysisContext()
    ctx.contextualStrings[.general] = termos
    try? await analyzer.setContext(ctx)
  }
  let coletor = Task { () -> [[String: Any]] in
    var segs: [[String: Any]] = []
    for try await r in t.results {
      var palavras: [[String: Any]] = []
      for run in r.text.runs {
        var w: [String: Any] = ["w": String(r.text[run.range].characters)]
        if let tr = run.audioTimeRange { w["s"] = tr.start.seconds; w["e"] = tr.end.seconds }
        if let c = run.transcriptionConfidence { w["c"] = c }
        palavras.append(w)
      }
      segs.append(["s": r.range.start.seconds, "e": r.range.end.seconds,
                   "texto": String(r.text.characters), "palavras": palavras])
    }
    return segs
  }
  if let ultimo = try await analyzer.analyzeSequence(from: file) {
    try await analyzer.finalizeAndFinish(through: ultimo)
  } else {
    await analyzer.cancelAndFinishNow()
  }
  let segs = try await coletor.value
  try gravarJSON(["idioma": "pt-BR", "motor": "Apple SpeechTranscriber (no Mac)", "segmentos": segs], outPath)
  print("transcricao: \(segs.count) trechos -> \(outPath)")
}

let args = CommandLine.arguments
guard args.count >= 3 else { print("uso: fala <audio.wav> <saida.json> [glossario.json]"); exit(2) }
let sem = DispatchSemaphore(value: 0)
var codigo: Int32 = 0
Task {
  do {
    if #available(macOS 26.0, *) {
      try await transcrever(args[1], args[2], args.count >= 4 ? args[3] : nil)
    } else {
      print("precisa do macOS 26 ou mais novo"); codigo = 1
    }
  } catch { print("ERRO: \(error)"); codigo = 1 }
  sem.signal()
}
sem.wait()
exit(codigo)
