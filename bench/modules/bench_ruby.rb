require "dagger"
require "dagger/clients/roots"

class BenchRuby
  extend Dagger::Mod::Object
  include Dagger::Clients::Roots

  field :count, default: 0 #: Integer

  function "tick"
  #: (by: Integer) -> BenchRuby
  def tick(by:) = BenchRuby.new(count: count + by)

  function "n API calls, one after the other."
  #: (n: Integer, salt: String) -> Integer
  def calls(n:, salt:)
    count + (0...n).sum { |i| core.directory.with_new_file(path: "f", contents: "#{salt} EDIT #{i}").file(path: "f").contents.size }
  end

  function "One API call with n objects as arguments."
  #: (n: Integer, salt: String) -> Integer
  def fan(n:, salt:)
    d = (0...n).reduce(core.directory) { |dir, i| dir.with_directory(path: "d#{i}", source: core.directory.with_new_file(path: "f", contents: "#{salt} #{i}")) }
    count + d.entries.size
  end
end
