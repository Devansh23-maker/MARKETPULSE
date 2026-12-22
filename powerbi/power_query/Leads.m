let
  Raw = Csv.Document(File.Contents(ExportRoot & "\acquisition.csv"),[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Raw,[PromoteAllScalars=true]),
  Selected = Table.SelectColumns(Headers,{"mql_id", "origin", "converted", "orders90"}),
  Clean = Table.ReplaceValue(Selected,"",null,Replacer.ReplaceValue,Table.ColumnNames(Selected)),
  Typed = Table.TransformColumnTypes(Clean,{{"mql_id", type text}, {"origin", type text}, {"converted", type text}, {"orders90", Int64.Type}},"en-US")
in Typed
