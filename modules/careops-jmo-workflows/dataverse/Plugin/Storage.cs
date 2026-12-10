// SPDX-License-Identifier: Apache-2.0
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Runtime.Serialization.Json;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

namespace Jmo.Dataverse
{
    internal sealed class Row
    {
        internal Row(string table, Guid id, IDictionary<string, object> fields, string version = null)
        {
            Table = table;
            Id = id;
            Fields = new Dictionary<string, object>(fields, StringComparer.Ordinal);
            Version = version;
        }

        internal string Table { get; }
        internal Guid Id { get; }
        internal string Version { get; }
        internal Dictionary<string, object> Fields { get; }
        internal string Text(string field) =>
            Fields.TryGetValue(field, out var value) ? Convert.ToString(value, CultureInfo.InvariantCulture) ?? "" : "";
        internal int Number(string field) => int.TryParse(Text(field), NumberStyles.Integer, CultureInfo.InvariantCulture, out var value)
            ? value : 0;
        internal DateTime? Date(string field) =>
            Fields.TryGetValue(field, out var value) && value is DateTime date ? date : (DateTime?)null;
    }

    internal interface IStore
    {
        Row Draft(string table, Guid id);
        Row Get(string table, Guid id);
        IReadOnlyList<Row> Find(string table, IDictionary<string, object> fields);
        Row Add(string table, string key, Guid owner, bool team, IDictionary<string, object> fields);
        void Change(Row previous, IDictionary<string, object> fields);
    }

    internal sealed class Rejected : Exception
    {
        internal Rejected(string reason) : base(reason) { }
    }

    internal sealed class Outcome
    {
        internal Outcome(string status, Guid record, Guid receipt, string reference)
        {
            Status = status; Record = record; Receipt = receipt; Reference = reference;
        }

        internal string Status { get; }
        internal Guid Record { get; }
        internal Guid Receipt { get; }
        internal string Reference { get; }
    }

    internal static class Values
    {
        private static readonly Regex Identifier = new Regex("\\A[a-z0-9][a-z0-9-]{0,63}\\z", RegexOptions.CultureInvariant);
        private static readonly Regex Digest = new Regex("\\A[0-9a-f]{64}\\z", RegexOptions.CultureInvariant);
        internal static Dictionary<string, object> Set(params object[] pairs)
        {
            var fields = new Dictionary<string, object>(StringComparer.Ordinal);
            for (var i = 0; i < pairs.Length; i += 2) fields.Add((string)pairs[i], pairs[i + 1]);
            return fields;
        }

        internal static void Require(bool condition, string reason)
        {
            if (!condition) throw new Rejected(reason);
        }

        internal static string Token(string value, string field)
        {
            Require(value != null && Identifier.IsMatch(value), "invalid-" + field);
            return value;
        }

        internal static string Required(string value, int limit, string field)
        {
            Require(!string.IsNullOrWhiteSpace(value) && value.Length <= limit, "invalid-" + field);
            return value;
        }

        internal static string Fingerprint(string value)
        {
            Require(value != null && Digest.IsMatch(value), "invalid-evidence-digest");
            return value;
        }

        internal static Guid Id(string value, string field)
        {
            Require(Guid.TryParse(value, out var id) && id != Guid.Empty, "invalid-" + field);
            return id;
        }

        internal static DateTime Date(Row row, string field) =>
            row.Date(field) ?? throw new Rejected("missing-" + field);

        internal static string Key(params string[] parts)
        {
            var input = new StringBuilder();
            foreach (var part in parts)
            {
                var value = part ?? "";
                input.Append(value.Length.ToString(CultureInfo.InvariantCulture)).Append(':').Append(value);
            }
            return Hash(input.ToString());
        }

        internal static string Hash(string text)
        {
            using (var hash = SHA256.Create())
                return BitConverter.ToString(hash.ComputeHash(Encoding.UTF8.GetBytes(text))).Replace("-", "").ToLowerInvariant();
        }

        internal static Guid RecordId(string table, string key)
        {
            var value = Key(table, key);
            return Guid.ParseExact(value.Substring(0, 32), "N");
        }

        internal static string Iso(DateTime value) => value.ToString("O", CultureInfo.InvariantCulture);

        internal static T Json<T>(string value)
        {
            try
            {
                using (var input = new MemoryStream(Encoding.UTF8.GetBytes(value)))
                    return (T)new DataContractJsonSerializer(typeof(T)).ReadObject(input);
            }
            catch (System.Runtime.Serialization.SerializationException) { throw new Rejected("invalid-json"); }
            catch (System.Xml.XmlException) { throw new Rejected("invalid-json"); }
        }
    }
}
