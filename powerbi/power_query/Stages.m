let
  Raw = Csv.Document(File.Contents(ExportRoot & "\stages.csv"),[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Raw,[PromoteAllScalars=true]),
  Selected = Table.SelectColumns(Headers,{"stage", "median", "p90"}),
  Clean = Table.ReplaceValue(Selected,"",null,Replacer.ReplaceValue,Table.ColumnNames(Selected)),
  Typed = Table.TransformColumnTypes(Clean,{{"stage", type text}, {"median", type number}, {"p90", type number}},"en-US")
in Typed
