let
  Raw = Csv.Document(File.Contents(ExportRoot & "\sensitivity.csv"),[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Raw,[PromoteAllScalars=true]),
  Selected = Table.SelectColumns(Headers,{"scenario", "capacity", "exposure_share", "incident_share"}),
  Clean = Table.ReplaceValue(Selected,"",null,Replacer.ReplaceValue,Table.ColumnNames(Selected)),
  Typed = Table.TransformColumnTypes(Clean,{{"scenario", type text}, {"capacity", Int64.Type}, {"exposure_share", type number}, {"incident_share", type number}},"en-US")
in Typed
