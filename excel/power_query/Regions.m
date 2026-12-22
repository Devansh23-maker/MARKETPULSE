let
  Source = Csv.Document(File.Contents(ExportRoot & "\regions.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Typed = Table.TransformColumnTypes(Headers, {{"state", type text}, {"orders", Int64.Type}, {"eligible", Int64.Type}, {"late", Int64.Type}, {"late_rate", type number}, {"gmv", Currency.Type}, {"exposure", Currency.Type}}, "en-US")
in Typed
