{
  MediumMasters: turn the selected plugins into medium masters (for the MediumMasters F4SE plugin, Fallout 4 OG).

  Select one or more plugins in FO4Edit and apply this script. For each one it:
    - checks that the plugin adds no new worldspace (this is untested with medium masters, as it was with light ones)
    - checks that every new record's object ID (the last six hex digits) is 000001-00FFFF
    - checks that the plugin is not already light (ESL flag)
  and only if all checks pass, sets TES4 record flag 0x400 (Starfield's medium flag) and the header's Next Object ID
  to one above the highest object ID in use (MediumMasters loads a medium-flagged plugin as a full one when that
  value is above 010000, so a plugin flagged by accident can't lose records).

  Records above 00FFFF must be renumbered first (for example with FO4Edit's "Change FormID" on each, or by
  compacting); the script lists them and leaves the plugin unchanged.
}
unit MediumMastersSetMediumFlag;

const
  kMediumFlag = $400;
  kLightFlag = $200;

var
  selected: TStringList;
  maxObject: cardinal;

function Initialize: integer;
begin
  selected := TStringList.Create;
  selected.Sorted := True;
  selected.Duplicates := dupIgnore;
  Result := 0;
end;

function Process(e: IInterface): integer;
begin
  selected.Add(GetFileName(GetFile(e)));
  Result := 0;
end;

function CheckFile(f: IwbFile): boolean;
var
  i, bad, worlds: integer;
  rec: IInterface;
  id, objectID: cardinal;
begin
  Result := False;
  bad := 0;
  worlds := 0;
  maxObject := 0;
  for i := 0 to Pred(RecordCount(f)) do begin
    rec := RecordByIndex(f, i);
    if Signature(rec) = 'TES4' then continue;
    if not IsMaster(rec) then continue;
    id := FixedFormID(rec);
    objectID := id and $FFFFFF;
    if objectID > maxObject then maxObject := objectID;
    if (objectID = 0) or (objectID > $FFFF) then begin
      Inc(bad);
      if bad <= 50 then
        AddMessage(Format('  %s: object ID %.6x is above 00FFFF: renumber it first', [Name(rec), objectID]));
    end;
    if Signature(rec) = 'WRLD' then begin
      Inc(worlds);
      AddMessage(Format('  %s: new worldspace', [Name(rec)]));
    end;
  end;
  if bad > 50 then AddMessage(Format('  ... and %d more', [bad - 50]));
  if bad > 0 then
    AddMessage(Format('%s: %d new records are above 00FFFF; not changed', [GetFileName(f), bad]))
  else if worlds > 0 then
    AddMessage(Format('%s: adds %d new worldspace(s); not changed', [GetFileName(f), worlds]))
  else
    Result := True;
end;

function Finalize: integer;
var
  i: integer;
  f: IwbFile;
  hdr: IInterface;
  flags: cardinal;
begin
  Result := 0;
  for i := 0 to Pred(FileCount) do begin
    f := FileByIndex(i);
    if not GetIsEditable(f) then continue;
    if selected.IndexOf(GetFileName(f)) < 0 then continue;
    hdr := ElementByIndex(f, 0);
    flags := GetElementNativeValues(hdr, 'Record Header\Record Flags');
    if (flags and kLightFlag) <> 0 then begin
      AddMessage(GetFileName(f) + ': is a light plugin (ESL flag); remove that flag first if you want it medium');
      continue;
    end;
    if (flags and kMediumFlag) <> 0 then begin
      AddMessage(GetFileName(f) + ': already medium');
      continue;
    end;
    AddMessage('Checking ' + GetFileName(f));
    if not CheckFile(f) then continue;
    SetElementNativeValues(hdr, 'Record Header\Record Flags', flags or kMediumFlag);
    if maxObject < $800 then maxObject := $7FF;
    SetElementNativeValues(hdr, 'HEDR\Next Object ID', maxObject + 1);
    AddMessage(Format('%s: medium flag set (TES4 flag 0x400), Next Object ID %.6x. Save the plugin.', [GetFileName(f), maxObject + 1]));
  end;
  selected.Free;
end;

end.
